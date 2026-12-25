import './ui/style.css';
import { Field } from './field/field';
import { Scene } from './render/scene';
import { coach } from './sim/coach';
import { complex, simple } from './sim/scenarios';
import { describe } from './sim/material';
import { UNITS, unit } from './sim/units';
import { Link, Machine, Port, TICKS_PER_DAY, World } from './sim/world';
import { UI, gist, h } from './ui/ui';

const KEY = 'refinery-sim-save', SECONDS_PER_DAY = 60;
const store = { get: () => { try { return localStorage.getItem(KEY); } catch { return null; } }, set: (v: string) => { try { localStorage.setItem(KEY, v); } catch { /* storage may be unavailable */ } } };
const canvas = document.getElementById('view') as HTMLCanvasElement, scene = new Scene(canvas);
let world = new World(), sel: Machine | Link | null = null, tool: string | null = null, rot = 0, from: Port | null = null, speed = 0, last = 1, viewing = false;
let dirty = false;
const mouse = { x: 0, y: 0, over: false }, keys = new Set<string>();

const select = (s: Machine | Link | null) => { sel = s; ui.inspect(s); };
const setTool = (t: string | null) => { tool = t; from = null; scene.portState.from = undefined; scene.showPath(null); if (t) select(null); refresh(); };
let field: Field | null = null, walking = false, jump = false, look: { x: number; y: number } | null = null;
const ui = new UI({
  walk: v => { if (v !== undefined && v !== walking) setWalk(v); return walking; },
  world: () => world, select, tool: setTool, focus: m => { if (walking) { field!.spawn(world, m); select(m); return; } scene.focus.set(m.x + 2, 0, m.y + 2); scene.pan(0, 0); select(m); }, current: () => tool, selection: () => sel, remove, refresh,
  speed: n => { if (n !== undefined) { if (n) last = n; speed = n; } return speed; }, xray: v => { if (v !== undefined) { scene.xray = v; if (field) field.xray = v; } return scene.xray; },
  hasSave: () => !!store.get(), start,
}, scene.icons());

const fade = document.getElementById('fade')!, locked = () => document.pointerLockElement === canvas;
const lock = () => { try { Promise.resolve(canvas.requestPointerLock()).catch(() => { /* dragging still turns the view */ }); } catch { /* dragging still turns the view */ } };
/** Step down into the plant, or back up to the blueprint. Both draw the same running world. */
function setWalk(on: boolean) {
  setTool(null); walking = on; keys.clear(); fade.classList.add('on');
  setTimeout(() => { if (walking !== on) return; if (on) { field ??= new Field(scene.renderer); field.xray = scene.xray; field.spawn(world, sel && !('path' in sel) ? sel : null, { x: scene.focus.x, y: scene.focus.z }); lock(); } else { if (locked()) document.exitPointerLock(); if (field) { const t = field.tile(); scene.focus.set(t.x, 0, t.y); scene.pan(0, 0); } } ui.field(on); shown = on; canvas.style.cursor = on ? 'none' : 'default'; fade.classList.remove('on'); }, 230);
}
let shown = false;
const typing = () => document.activeElement?.tagName === 'INPUT';
function walkFrame(dt: number, now: number) {
  const f = field!, k = (a: string, b: string) => (keys.has(a) || keys.has(b) ? 1 : 0), inp = ui.busy ? { fwd: 0, side: 0, run: false, jump: false } : { fwd: k('w', 'arrowup') - k('s', 'arrowdown'), side: k('d', 'arrowright') - k('a', 'arrowleft'), run: keys.has('shift'), jump }; jump = false;
  f.frame(world, dt, ui.busy ? 0 : speed, inp, sel);
  if (now - uiAt > 160) {
    const t = f.aim(), lad = !f.body.climbing && f.body.nearLadder(f.site), tips = f.body.climbing ? 'W climbs, S goes down, Space steps onto a platform' : `${lad ? 'E climbs the ladder.  ' : ''}WASD walk, Shift run, Space jump, C first or third person, V X-ray, Tab blueprint${locked() ? '' : '.  Click to look around'}`;
    ui.aim(!t ? null : 'path' in t ? [h('b', {}, describe(t.sample).name), h('p', {}, `${t.flow.toFixed(1)} kb/d to the ${unit(world.byId(t.b).type).name}`), h('p', {}, 'E opens controls')] : [h('b', {}, unit(t.type).name), h('p', { className: t.level }, t.text), lad ? null : h('p', {}, 'E opens controls')], tips);
  }
}
function start(kind: string) {
  if (kind === 'walk') { start('complex'); setWalk(true); return; } if (walking) setWalk(false);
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
canvas.addEventListener('pointerdown', e => { if (walking) { look = { x: e.clientX, y: e.clientY }; if (!locked()) lock(); return; } mouse.x = e.clientX; mouse.y = e.clientY; mouse.over = true; drag = { x: e.clientX, y: e.clientY, moved: false, button: e.button }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => { if (walking) { if (field && (locked() || look)) { const dx = locked() ? e.movementX : e.clientX - look!.x, dy = locked() ? e.movementY : e.clientY - look!.y, k = locked() ? 0.0022 : 0.005; if (look) look = { x: e.clientX, y: e.clientY }; field.body.yaw -= dx * k; field.body.pitch = Math.max(-1.45, Math.min(1.45, field.body.pitch - dy * k)); } return; } mouse.x = e.clientX; mouse.y = e.clientY; mouse.over = dirty = true; if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (!drag.moved && Math.hypot(dx, dy) > 6) drag.moved = true; if (drag.moved) { const k = scene.zoom / innerHeight; scene.pan(-dx * k, -dy * k * 1.215); drag.x = e.clientX; drag.y = e.clientY; } } });
canvas.addEventListener('pointerup', e => { look = null; if (walking) return; const d = drag; drag = null; if (!d || d.moved) return; refresh(); if (d.button === 2) cancel(); else if (d.button === 0) click(e.shiftKey); });
canvas.addEventListener('pointerleave', () => { if (walking) return; mouse.over = false; refresh(); }); canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => { e.preventDefault(); if (walking) return; const a = scene.pick(e.clientX, e.clientY); scene.setZoom(scene.zoom * Math.exp(Math.sign(e.deltaY) * Math.min(0.22, Math.abs(e.deltaY) * 0.0016))); const b = scene.pick(e.clientX, e.clientY); scene.pan(a.x - b.x, a.y - b.y); }, { passive: false });
addEventListener('resize', () => scene.resize()); addEventListener('blur', () => keys.clear());
addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
addEventListener('keydown', e => {
  const k = e.key.toLowerCase(); if (ui.busy) { if (k === 'escape') ui.close(); return; } if (e.ctrlKey || e.metaKey || e.altKey) return; const field_ = typing(); keys.add(k); if (k === 'tab') { e.preventDefault(); setWalk(!walking); return; }
  if (walking && field) { if (k === ' ') { e.preventDefault(); jump = true; } else if (k === 'c') field.third = !field.third; else if (k === 'e') { const l = !field.body.climbing && field.body.nearLadder(field.site), t = field.aim(); if (l) field.body.grab(l); else if (t) { select(t); if (locked()) document.exitPointerLock(); canvas.style.cursor = 'default'; } } else if (k === 'v') ui_xray(); else if (k === 'f') { if (locked()) document.exitPointerLock(); ui.finance(); } else if (k === 'escape') select(null); return; }
  if (k === ' ') { e.preventDefault(); (document.activeElement as HTMLElement)?.blur(); speed = speed ? 0 : last; } else if (k === 'escape') cancel(); else if (k === 'r' && tool) { rot = (rot + 1) % 4; refresh(); } else if (k === 'delete' || k === 'x') remove(); else if (k === 'v') scene.xray = !scene.xray; else if (k === 'f') ui.finance(); else if (!field_) { const i = '1234567890-='.indexOf(k), u = i >= 0 ? UNITS[i] : null; if (u && world.canBuild(u.type) && world.cash >= u.cost) setTool(u.type); }
});

const ui_xray = () => { scene.xray = !scene.xray; if (field) field.xray = scene.xray; };
let prev = performance.now(), owed = 0, uiAt = 0, saveAt = prev;
function loop(now: number) {
  const dt = Math.min(0.1, (now - prev) / 1000); prev = now; if (!ui.busy) { owed += dt * speed * TICKS_PER_DAY / SECONDS_PER_DAY; const until = performance.now() + 14; while (owed >= 1) { world.step(); owed--; if (performance.now() > until) { owed = 0; break; } } }
  if (shown && field) { walkFrame(dt, now); if (now - uiAt > 160) { uiAt = now; ui.tick(); } if (now - saveAt > 10000) { saveAt = now; if (!viewing && world.machines.length) store.set(world.save()); } requestAnimationFrame(loop); return; }
  const c = world.goal === 0 && !world.sandbox ? coach(world) : null; scene.portState.hint = c?.ports ? new Set(c.ports) : undefined;
  const s = scene.zoom * dt * 0.75; if (keys.size && !ui.busy) scene.pan(((keys.has('d') || keys.has('arrowright') ? 1 : 0) - (keys.has('a') || keys.has('arrowleft') ? 1 : 0)) * s, ((keys.has('s') || keys.has('arrowdown') ? 1 : 0) - (keys.has('w') || keys.has('arrowup') ? 1 : 0)) * s);
  scene.frame(world, dt, ui.busy ? 0 : speed, sel); ui.drawBadges(world, m => { const z = world.size(unit(m.type), m.rot); return scene.project(m.x + z.w / 2, 0, m.y + z.h + 0.1); }, scene.zoom < 48);
  if (dirty && !drag) { dirty = false; refresh(); }
  if (now - uiAt > 160) { uiAt = now; ui.tick(); if (mouse.over && !drag) refresh(); } if (now - saveAt > 10000) { saveAt = now; if (!viewing && world.machines.length) store.set(world.save()); }
  requestAnimationFrame(loop);
}
addEventListener('pagehide', () => { if (!viewing && world.machines.length) store.set(world.save()); });
/** Used by the browser tests. */
(window as any).game = { get world() { return world; }, get field() { return field; }, walk: setWalk, scene, start, ui, run: (days: number) => { for (let i = 0; i < days * TICKS_PER_DAY; i++) world.step(); }, select };
ui.menu(); requestAnimationFrame(loop);
