import './ui/style.css';
import { loadHeroes } from './render/hero';
import { Scene } from './render/scene';
import { complex, simple } from './sim/scenarios';
import { describe } from './sim/material';
import { UNITS, unit } from './sim/units';
import { Link, Machine, Port, TICKS_PER_DAY, World } from './sim/world';
import { UI, gist, h } from './ui/ui';

const KEY = 'refinery-sim-save', SECONDS_PER_DAY = 60;
const store = { get: () => { try { return localStorage.getItem(KEY); } catch { return null; } }, set: (v: string) => { try { localStorage.setItem(KEY, v); } catch { /* storage may be unavailable */ } } };
await loadHeroes();
const canvas = document.getElementById('view') as HTMLCanvasElement, scene = new Scene(canvas);
let world = new World(), sel: Machine | Link | null = null, tool: string | null = null, rot = 0, from: Port | null = null, speed = 0, last = 1, viewing = false;
let dirty = false;
const mouse = { x: 0, y: 0, over: false }, keys = new Set<string>();

const select = (s: Machine | Link | null) => { sel = s; ui.inspect(s); };
const setTool = (t: string | null) => { tool = t; from = null; scene.portState.from = undefined; scene.showPath(null); if (t) select(null); refresh(); };
const ui = new UI({
  world: () => world, select, tool: setTool, focus: m => { scene.focus.set(m.x + 2, 0, m.y + 2); scene.pan(0, 0); select(m); }, current: () => tool, selection: () => sel, remove, refresh,
  speed: n => { if (n !== undefined) { if (n) last = n; speed = n; } return speed; }, xray: v => { if (v !== undefined) scene.xray = v; return scene.xray; },
  hasSave: () => !!store.get(), start,
}, scene.icons());

function start(kind: string) {
  viewing = kind === 'simple' || kind === 'complex';
  if (kind === 'continue') { try { world = World.load(store.get()!); } catch { world = new World(); world.say('Your save could not be opened, so this is a new game.', 'warn'); } }
  else if (kind === 'simple') world = simple().w; else if (kind === 'complex') world = complex().w;
  else { world = new World(Math.floor(performance.now() * 1000) | 0); if (kind === 'sandbox') { world.sandbox = true; world.cash = 50000; } }
  ui.reset(); setTool(null); select(null); speed = last = 1; frameAll();
}
function frameAll() { if (!world.machines.length) { scene.focus.set(30, 0, 26); scene.setZoom(34); return; } const xs = world.machines.flatMap(m => { const s = world.size(unit(m.type), m.rot); return [m.x, m.x + s.w]; }), ys = world.machines.flatMap(m => { const s = world.size(unit(m.type), m.rot); return [m.y, m.y + s.h]; }), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys); scene.setZoom(Math.max((y1 - y0) * 0.95 + 14, ((x1 - x0) + 5) / (Math.max(400, innerWidth - 330) / innerHeight))); const px = scene.zoom / innerHeight; scene.focus.set((x0 + x1) / 2 - 155 * px, 0, (y0 + y1) / 2 + 20 * px); scene.pan(0, 0); }
function remove() { if (!sel) return; if ('path' in sel) world.unlink(sel); else world.remove(sel); select(null); refresh(); }
function portNear(x: number, y: number) { let best: Port | null = null, d = 0.75; for (const p of world.ports()) { const e = Math.hypot(p.x + 0.5 - x, p.y + 0.5 - y); if (e < d) { d = e; best = p; } } return best; }
/** The port meant by the pointer: the nearest one, or a free matching port on the unit under it. */
function target(): Port | null {
  const g = scene.pick(mouse.x, mouse.y), p = portNear(g.x, g.y); if (p && !(from && (p.out === from.out || p.machine === from.machine))) return p; if (!from) return p;
  const m = scene.pickMachine(mouse.x, mouse.y); if (!m || m === from.machine) return null; const want = world.portsAt(m).filter(q => q.out !== from!.out); return want.find(q => !world.links.some(l => (q.out ? l.a === m.id && l.ap === q.index : l.b === m.id && l.bp === q.index))) ?? want[0] ?? null;
}
const spot = () => { const g = scene.pick(mouse.x, mouse.y), d = world.size(unit(tool!), rot); return { x: Math.round(g.x - d.w / 2), y: Math.round(g.y - d.h / 2) }; };

function refresh() {
  if (tool) { const s = spot(), bad = world.siteProblem(tool, s.x, s.y, rot); scene.showGhost(mouse.over ? tool : null, s.x, s.y, rot, !bad, world); ui.hint(bad ?? `Click to build ${unit(tool).name}. R rotates, right-click cancels.`, !!bad); ui.hover(0, 0, null); return; }
  scene.showGhost(null); const t = mouse.over ? target() : null; scene.portState.hover = t?.key; canvas.style.cursor = t ? 'pointer' : 'default';
  if (from) { let msg = `Connecting ${from.def.name}. Click ${from.out ? 'a blue input' : 'an orange output'}, or right-click to cancel.`, bad = false; scene.showPath(null); if (t) { const r = from.out ? world.plan(from, t) : world.plan(t, from); if (typeof r === 'string') { msg = r; bad = true; } else { scene.showPath(r); msg = `Connect to ${unit(t.machine.type).name}, ${t.def.name}: $${r.length * 2}k`; } } ui.hint(msg, bad); }
  else { ui.hint(null); }
  if (t) { const b = (t.out ? t.machine.outs : t.machine.ins)[t.index], fl = (t.out ? t.machine.outFlow : t.machine.inFlow)[t.index]; ui.hover(mouse.x, mouse.y, [h('b', {}, `${unit(t.machine.type).name}: ${t.def.name}`), h('p', { className: 'soft' }, describe(b.m).name === 'Empty' ? (t.out ? 'Output, empty' : 'Input, empty') : `${describe(b.m).name}, ${gist(b.m)}, ${fl.toFixed(1)} kb/d`)]); }
  else { const g = scene.pick(mouse.x, mouse.y), m = mouse.over ? scene.pickMachine(mouse.x, mouse.y) : undefined, l = !m && mouse.over ? world.linkAt(Math.floor(g.x), Math.floor(g.y)) : undefined; ui.hover(mouse.x, mouse.y, m ? [h('b', {}, unit(m.type).name), h('p', { className: m.level }, m.text)] : l ? [h('b', {}, describe(l.sample).name), h('p', { className: 'soft' }, `${l.flow.toFixed(1)} kb/d, ${gist(l.sample)}`)] : null); }
}
function click(keep: boolean) {
  if (tool) { const s = spot(), r = world.build(tool, s.x, s.y, rot); if (typeof r === 'string') { ui.hint(r, true); return; } if (!keep && !['dock', 'tank'].includes(tool)) setTool(null); if (!tool) select(r); refresh(); return; }
  const t = target();
  if (from) { if (t) { const r = from.out ? world.connect(from, t) : world.connect(t, from); if (typeof r === 'string') { ui.hint(r, true); return; } if (!keep) { from = null; scene.portState.from = undefined; scene.showPath(null); } if (sel && !('path' in sel)) ui.inspect(sel); } else cancel(); refresh(); return; }
  if (t) { from = t; scene.portState.from = t; refresh(); return; }
  const m = scene.pickMachine(mouse.x, mouse.y), g = scene.pick(mouse.x, mouse.y); select(m ?? world.linkAt(Math.floor(g.x), Math.floor(g.y)) ?? null);
}
function cancel() { if (from) { from = null; scene.portState.from = undefined; scene.showPath(null); } else if (tool) setTool(null); else select(null); refresh(); }

let drag: { x: number; y: number; moved: boolean; button: number } | null = null;
canvas.addEventListener('pointerdown', e => { mouse.x = e.clientX; mouse.y = e.clientY; mouse.over = true; drag = { x: e.clientX, y: e.clientY, moved: false, button: e.button }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => { mouse.x = e.clientX; mouse.y = e.clientY; mouse.over = dirty = true; if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (!drag.moved && Math.hypot(dx, dy) > 6) drag.moved = true; if (drag.moved) { const k = scene.zoom / innerHeight; scene.pan(-dx * k, -dy * k * 1.215); drag.x = e.clientX; drag.y = e.clientY; } } });
canvas.addEventListener('pointerup', e => { const d = drag; drag = null; if (!d || d.moved) return; refresh(); if (d.button === 2) cancel(); else if (d.button === 0) click(e.shiftKey); });
canvas.addEventListener('pointerleave', () => { mouse.over = false; refresh(); }); canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => { e.preventDefault(); const a = scene.pick(e.clientX, e.clientY); scene.setZoom(scene.zoom * Math.exp(Math.sign(e.deltaY) * Math.min(0.22, Math.abs(e.deltaY) * 0.0016))); const b = scene.pick(e.clientX, e.clientY); scene.pan(a.x - b.x, a.y - b.y); }, { passive: false });
addEventListener('resize', () => scene.resize()); addEventListener('blur', () => keys.clear());
addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
addEventListener('keydown', e => {
  const k = e.key.toLowerCase(); if (ui.busy) { if (k === 'escape') ui.close(); return; } if (e.ctrlKey || e.metaKey || e.altKey) return; const field = document.activeElement?.tagName === 'INPUT'; keys.add(k);
  if (k === ' ') { e.preventDefault(); (document.activeElement as HTMLElement)?.blur(); speed = speed ? 0 : last; } else if (k === 'escape') cancel(); else if (k === 'r' && tool) { rot = (rot + 1) % 4; refresh(); } else if (k === 'delete' || k === 'x') remove(); else if (k === 'v') scene.xray = !scene.xray; else if (k === 'f') ui.finance(); else if (!field) { const i = '1234567890-='.indexOf(k), u = i >= 0 ? UNITS[i] : null; if (u && world.canBuild(u.type) && world.cash >= u.cost) setTool(u.type); }
});

let prev = performance.now(), owed = 0, uiAt = 0, saveAt = prev;
function loop(now: number) {
  const dt = Math.min(0.1, (now - prev) / 1000); prev = now; if (!ui.busy) { owed += dt * speed * TICKS_PER_DAY / SECONDS_PER_DAY; const until = performance.now() + 14; while (owed >= 1) { world.step(); owed--; if (performance.now() > until) { owed = 0; break; } } }
  const s = scene.zoom * dt * 0.75; if (keys.size && !ui.busy) scene.pan(((keys.has('d') || keys.has('arrowright') ? 1 : 0) - (keys.has('a') || keys.has('arrowleft') ? 1 : 0)) * s, ((keys.has('s') || keys.has('arrowdown') ? 1 : 0) - (keys.has('w') || keys.has('arrowup') ? 1 : 0)) * s);
  scene.frame(world, dt, ui.busy ? 0 : speed, sel); ui.drawBadges(world, m => { const z = world.size(unit(m.type), m.rot); return scene.project(m.x + z.w / 2, 0, m.y + z.h + 0.1); }, scene.zoom < 48);
  if (dirty && !drag) { dirty = false; refresh(); }
  if (now - uiAt > 160) { uiAt = now; ui.tick(); if (mouse.over && !drag) refresh(); } if (now - saveAt > 10000) { saveAt = now; if (!viewing && world.machines.length) store.set(world.save()); }
  requestAnimationFrame(loop);
}
addEventListener('pagehide', () => { if (!viewing && world.machines.length) store.set(world.save()); });
/** Used by the browser tests. */
document.getElementById('loading')?.remove();
(window as any).game = { get world() { return world; }, scene, start, ui, run: (days: number) => { for (let i = 0; i < days * TICKS_PER_DAY; i++) world.step(); }, select };
ui.menu(); requestAnimationFrame(loop);
