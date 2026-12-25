import './ui/style.css';
import { Field } from './field/field';
import { loadHeroes } from './render/hero';
import { loadScenery, warm } from './field/scenery';
import { loadRigs } from './field/rig';
import { Scene } from './render/scene';
import { Governor, QUALITY } from './render/quality';
import { Sound } from './field/sound';
import { TILE } from './field/asset';
import { about, stops, tourPlant } from './field/tour';
import { coach } from './sim/coach';
import { Command, apply } from './sim/commands';
import { complex, simple } from './sim/scenarios';
import { describe } from './sim/material';
import { UNITS, unit } from './sim/units';
import { describeDisaster, ignite, repair, rupture } from './sim/disaster';
import { Link, Machine, Port, TICKS_PER_DAY, World } from './sim/world';
import { UI, gist, h } from './ui/ui';

const KEY = 'refinery-sim-save', SECONDS_PER_DAY = 60;
const store = { get: () => { try { return localStorage.getItem(KEY); } catch { return null; } }, set: (v: string) => { try { localStorage.setItem(KEY, v); } catch { /* storage may be unavailable */ } } };
await Promise.all([loadHeroes(), loadScenery()]); await loadRigs(); warm();
const canvas = document.getElementById('view') as HTMLCanvasElement, scene = new Scene(canvas);
let world = new World(), sel: Machine | Link | null = null, tool: string | null = null, rot = 0, from: Port | null = null, speed = 0, last = 1, viewing = false;
let dirty = false;
const mouse = { x: 0, y: 0, over: false }, keys = new Set<string>();

const select = (s: Machine | Link | null) => { sel = s; ui.inspect(s); };
const setTool = (t: string | null) => { tool = t; from = null; scene.portState.from = undefined; scene.showPath(null); if (t) select(null); refresh(); };
let fresh = false; document.addEventListener('pointerlockchange', () => { fresh = true; });
let visiting = 0, fighting = 0, hosing = 0, alarm = 0, work = 0, field: Field | null = null, walking = false, jump = false, look: { x: number; y: number } | null = null;
const gov = new Governor(), sound = new Sound(), act = (c: Command) => apply(world, c), prefs = (k: string, v?: string) => { try { if (v !== undefined) localStorage.setItem(k, v); return localStorage.getItem(k); } catch { return null; } };
const useQuality = () => { scene.quality(QUALITY[gov.level]); field?.quality(QUALITY[gov.level]); };
{ const q = prefs('refinery-sim-quality'); if (q === 'low' || q === 'medium' || q === 'high') gov.set(q); sound.on = prefs('refinery-sim-sound') !== 'off'; }
const ui = new UI({
  act, drill: k => { const r = act({ do: 'drill', kind: k }); if (typeof r === 'string') return r; const d = world.disasters.find(d => d.drill); if (d && k === 'fire') { if (walking) field!.spawnFight(world, d); else { fighting = d.id; setWalk(true); } return true; } const i = world.incidents.find(i => i.drill)!; visiting = i.id; if (walking) { field!.spawnNear(world, i); visiting = 0; } else setWalk(true); return true; }, fight: d => { fighting = d.id; setWalk(true); }, visit: i => { visiting = i.id; setWalk(true); }, quality: v => { if (v) { gov.set(v as any); prefs('refinery-sim-quality', v); useQuality(); } return gov.choice; }, sound: v => { if (v !== undefined) { sound.on = v; prefs('refinery-sim-sound', v ? 'on' : 'off'); } return sound.on; },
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
  setTimeout(() => { if (walking !== on) return; if (on) { if (!field) { field = new Field(scene.renderer); field.quality(QUALITY[gov.level]); field.fx.onBlast = (at, k) => sound.boom(k, at.distanceTo(field!.cam.position)); } sound.start(); field.xray = scene.xray; const job = world.incidents.find(i => i.id === visiting); visiting = 0; const fire = world.disasters.find(d => d.id === fighting); fighting = 0; if (fire) field.spawnFight(world, fire); else if (job) field.spawnNear(world, job); else field.spawn(world, sel && !('path' in sel) ? sel : null, { x: scene.focus.x, y: scene.focus.z }); lock(); } else { if (locked()) document.exitPointerLock(); if (field) { const t = field.tile(); scene.focus.set(t.x, 0, t.y); scene.pan(0, 0); } } if (!on) { sound.mix(0, 0, 0); sound.fire(0, 0); hose(0); danger.style.opacity = '0'; } gov.pause(); ui.field(on); shown = on; canvas.style.cursor = on ? 'none' : 'default'; fade.classList.remove('on'); }, 230);
}
let shown = false;
const danger = document.body.appendChild(h('div', { id: 'danger' }));
/** Tell the world when the player's water starts or stops reaching a fire. */
function hose(id: number) { if (id === hosing) return; if (hosing) act({ do: 'hose', id: hosing, on: false }); hosing = id; if (id) act({ do: 'hose', id, on: true }); }
/** Fighting a fire from its monitor. Returns true while there is one to fight, so smaller jobs wait, unless you are standing at one (`quiet`). */
function fightFrame(f: Field, quiet: boolean) {
  const q = f.fight(world), on = !!q?.near && keys.has('e') && !ui.busy; f.fx.spray = on ? { id: q!.disaster.id, dir: f.sprayDir() } : null; const held = f.hosing(world), hit = on ? f.fx.struck : !!held; hose(speed ? (on ? (hit ? q!.disaster.id : 0) : held) : 0);
  const e = f.fx.exposure(world, f.body), max = Math.max(e.heat, e.gas); danger.style.opacity = String(Math.min(1, max * 1.3)); danger.className = e.gas > e.heat ? 'gas' : ''; sound.fire(speed ? Math.min(1, e.roar * 1.4) : 0, on ? 1 : 0); if (!q || quiet) return false; const engine = f.driving && f.traffic.car.kind === 'fireengine', now = performance.now(); if (now - uiAt <= 160 && !on && !engine) return true;
  const a = q.turn, way = Math.abs(a) < 0.45 ? 'ahead' : Math.abs(a) > 2.4 ? 'behind you' : a > 0 ? 'to your left' : 'to your right', at = f.usable()?.kind === 'release', d = world.disasters.find(d => d.id === held) ?? q.disaster, gas = d.kind === 'gas';
  ui.job([h('span', { className: 'bad' }, (d.drill ? 'Drill: ' : '') + describeDisaster(world, d)), h('small', {}, max > 0.45 ? (gas ? 'You are in the gas. Get out.' : 'Too hot. Step back.') : on || at || (engine && f.traffic.car.water) ? (hit ? 'On target. Hold it there.' : 'Missing. Look higher or lower until the water lands on it.') : engine ? (q.away < 55 ? 'In range. Stop and press R for water.' : `${Math.round(q.away / 5) * 5} m from the fire. Drive closer.`) : q.near ? `Hold E to spray. Aim with the mouse at ${gas ? 'the cloud’s source' : 'the base of the fire'}.` : `Fire monitor ${Math.round(q.dist / 5) * 5} m, ${way}. Look for the red water cannon, or use the fire engine.`), h('div', { className: 'bar bad' }, h('i', { style: `width:${d.heat * 100}%` })), d.boom > 0.05 ? h('small', { className: 'warn' }, `${d.machine ? 'Explosion' : 'Spread'} risk ${Math.round(d.boom * 100)}%`) : null].filter(Boolean) as Node[]); return true;
}
/** How long each job takes on site, in seconds, and what happens along the way. */
const JOBS: Record<string, { time: number; hold: string; find: string; steps: string[] }> = {
  leak: { time: 3.4, hold: 'Hold E to clamp the leak', find: 'Close. Follow the hiss and look for the spray.', steps: ['Raising the clamp', 'Closing the jaws', 'Tightening the bolts'] },
  valve: { time: 3.4, hold: 'Hold E to turn the wheel', find: 'Close. Look for the yellow wheel.', steps: ['Breaking it loose', 'Opening the valve'] },
  furnace: { time: 6, hold: 'Hold E to light the furnace', find: 'Close. Look for the burner panel beside the unit.', steps: ['Blowing out old gas with air', 'Lighting the pilot flames', 'Opening the main gas'] },
  pump: { time: 4.5, hold: 'Hold E to start the pump', find: 'Close. Look for the blue motor beside the unit.', steps: ['Checking the oil and the seal', 'Opening the inlet valve', 'Pressing start'] },
};
const typing = () => document.activeElement?.tagName === 'INPUT';
let foot = 0;
function walkFrame(dt: number, now: number) {
  document.body.classList.toggle('dialog', ui.busy);
  const f = field!, use = f.fight(world)?.near ? null : f.usable(), k = (a: string, b: string) => (keys.has(a) || keys.has(b) ? 1 : 0), inp = ui.busy ? { fwd: 0, side: 0, run: false, jump: false } : { fwd: k('w', 'arrowup') - k('s', 'arrowdown'), side: k('d', 'arrowright') - k('a', 'arrowleft'), run: keys.has('shift'), jump }; jump = false;
  const at = f.job(world), fire = fightFrame(f, !!at?.near && !f.fight(world)?.near), job = fire ? null : at; if (job?.near && keys.has('e') && !ui.busy) { work += dt / JOBS[job.incident.kind].time; if (work >= 1) { act({ do: 'fix', id: job.incident.id }); work = 0; keys.delete('e'); } } else work = Math.max(0, work - dt); f.effort = work; f.lever = f.driving ? k('r', '') - k('q', '') : 0;
  f.frame(world, dt, ui.busy ? 0 : speed, inp, sel); { const run = world.machines.reduce((a, m) => Math.max(a, m.util / (1 + Math.hypot((m.x + 2) * TILE - f.body.x, (m.y + 2) * TILE - f.body.z) / 40)), 0); sound.mix(speed ? 0.15 + run * 0.85 : 0, Math.max(f.spraying * 0.7, job?.incident.kind === 'leak' ? Math.min(1, 9 / (job.dist + 4)) : 0), speed ? f.building : 0, f.driving ? 0.35 + Math.min(1, Math.abs(f.traffic.car.v) / 16) * 0.65 : 0); if (!f.driving && f.body.onGround && f.body.speed > 0.6) { const n = Math.floor(f.man.anim.phase * 2); if (n !== foot) { foot = n; sound.step(f.body.speed, f.body.y > 0.6); } } }
  if (job) {
    const a = job.turn, way = Math.abs(a) < 0.45 ? 'ahead' : Math.abs(a) > 2.4 ? 'behind you' : a > 0 ? 'to your left' : 'to your right', i = job.incident, J = JOBS[i.kind], tip = job.near ? (work > 0.01 ? J.steps[Math.min(J.steps.length - 1, Math.floor(work * J.steps.length))] : J.hold) : job.dist < 25 ? J.find : `${Math.round(job.dist / 5) * 5} m, ${way}`;
    if (job.near || now - uiAt > 160) ui.job([(i.drill ? 'Drill: ' : '') + world.describeIncident(i), h('small', {}, tip), job.near ? h('div', { className: 'bar ok' }, h('i', { style: `width:${work * 100}%` })) : null].map(x => (typeof x === 'string' ? h('span', {}, x) : x)));
  } else if (!fire) ui.job(null);
  if (now - uiAt > 160) {
    tourFrame(f); const t = f.aim(), lad = !f.body.climbing && f.body.nearLadder(f.site), tips = f.body.climbing ? 'W climbs, S goes down, Space steps onto a platform' : f.driving ? `WASD drives, Space brakes, ${f.traffic.car.kind === 'fireengine' ? 'R turns the water on and off, look around to aim, ' : f.traffic.car.kind === 'forklift' ? 'R raises the forks, Q lowers them, ' : ''}C changes the view, E gets out` : `${use ? use.text + '.  ' : lad ? 'E climbs the ladder.  ' : ''}WASD walk, Shift run, Space jump, C first or third person, V X-ray, Tab blueprint${locked() ? '' : '.  Click to look around'}`;
    const busy = fire && f.fight(world)?.near, seen = t || f.driving || busy ? null : f.look(); ui.aim(busy ? null : !t ? (seen ? [h('b', {}, seen[0]), h('p', {}, seen[1])] : null) : 'path' in t ? [h('b', {}, describe(t.sample).name), h('p', {}, `${t.flow.toFixed(1)} kb/d to the ${unit(world.byId(t.b).type).name}`), h('p', {}, 'E opens controls')] : [h('b', {}, unit(t.type).name), h('p', { className: t.level }, t.text), lad || use ? null : h('p', {}, 'E opens controls')], tips);
  }
}
/** The guided walk: which unit is next, and how far along we are. */
let tour: { at: number; list: number[] } | null = null;
function tourStep(d: number) { if (!tour) return; tour.at = Math.max(0, Math.min(tour.list.length - 1, tour.at + d)); uiAt = 0; }
function tourFrame(f: Field) {
  const m = tour && world.machines.find(m => m.id === tour!.list[tour!.at]); if (!tour || !m) { f.lit.clear(); f.guide(world, null); ui.tour(null); return; }
  const t = about(world, m), g = f.guide(world, m)!; f.lit = new Set([...t.in, ...t.out].map(q => q.link.id)); const way = Math.abs(g.turn) < 0.45 ? 'ahead' : Math.abs(g.turn) > 2.4 ? 'behind you' : g.turn > 0 ? 'to your left' : 'to your right', row = (s: string, l: { text: string }[]) => (l.length ? h('div', {}, h('b', {}, s), ...l.slice(0, 5).map(q => h('p', {}, q.text)), l.length > 5 ? h('p', {}, `and ${l.length - 5} more`) : null) : null);
  ui.tour([h('small', {}, `Stop ${tour.at + 1} of ${tour.list.length}`), h('h2', {}, t.name), h('p', {}, t.text), row('Coming in', t.in), row('Going out', t.out), h('p', { className: 'way' }, g.dist < 12 ? 'You are here. Follow the glowing pipes.' : `${Math.round(g.dist / 5) * 5} m, ${way}. Look for the yellow marker.`), h('small', {}, 'N next, B back, G go there now, H end tour')]);
}
function start(kind: string) {
  if (walking) setWalk(false); tour = null; viewing = kind === 'simple' || kind === 'complex' || kind === 'tour';
  if (kind === 'continue') { try { world = World.load(store.get()!); } catch { world = new World(); world.say('Your save could not be opened, so this is a new game.', 'warn'); } }
  else if (kind === 'tour') world = tourPlant(); else if (kind === 'simple') world = simple().w; else if (kind === 'complex') world = complex().w;
  else { world = new World(Math.floor(performance.now() * 1000) | 0); if (kind === 'sandbox') { world.sandbox = true; world.cash = 50000; } }
  world.hazards = kind !== 'tour'; world.instant = false; ui.reset(); setTool(null); select(null); speed = last = 1; frameAll();
  if (kind === 'tour') { tour = { at: 0, list: stops(world).map(m => m.id) }; select(null); setWalk(true); }
}
function frameAll() { if (!world.machines.length) { scene.focus.set(30, 0, 26); scene.setZoom(34); return; } const xs = world.machines.flatMap(m => { const s = world.size(unit(m.type), m.rot); return [m.x, m.x + s.w]; }), ys = world.machines.flatMap(m => { const s = world.size(unit(m.type), m.rot); return [m.y, m.y + s.h]; }), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys); scene.setZoom(Math.max((y1 - y0) * 0.95 + 14, ((x1 - x0) + 5) / (Math.max(400, innerWidth - 330) / innerHeight))); const px = scene.zoom / innerHeight; scene.focus.set((x0 + x1) / 2 - 155 * px, 0, (y0 + y1) / 2 + 20 * px); scene.pan(0, 0); }
function remove() { if (!sel) return; const no = act('path' in sel ? { do: 'unlink', id: sel.id } : { do: 'remove', id: sel.id }); if (typeof no === 'string') { ui.hint(no, true); return; } select(null); refresh(); }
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
  if (tool) { const s = spot(), r = act({ do: 'build', type: tool, x: s.x, y: s.y, rot }) as Machine | string; if (typeof r === 'string') { ui.hint(r, true); return; } if (!keep && !['dock', 'tank'].includes(tool)) setTool(null); if (!tool) select(r); refresh(); return; }
  const t = target();
  if (from) { if (t) { const [pa, pb] = from.out ? [from, t] : [t, from], r = act({ do: 'connect', a: pa.machine.id, ap: pa.index, b: pb.machine.id, bp: pb.index }); if (typeof r === 'string') { ui.hint(r, true); return; } if (!keep) { from = null; scene.portState.from = undefined; scene.showPath(null); } if (sel && !('path' in sel)) ui.inspect(sel); } else cancel(); refresh(); return; }
  if (t) { from = t; scene.portState.from = t; refresh(); return; }
  const m = scene.pickMachine(mouse.x, mouse.y), g = scene.pick(mouse.x, mouse.y); select(m ?? world.linkAt(Math.floor(g.x), Math.floor(g.y)) ?? null);
}
function cancel() { if (from) { from = null; scene.portState.from = undefined; scene.showPath(null); } else if (tool) setTool(null); else select(null); refresh(); }

let drag: { x: number; y: number; moved: boolean; button: number } | null = null;
canvas.addEventListener('pointerdown', e => { if (walking) { look = { x: e.clientX, y: e.clientY }; if (!locked()) lock(); return; } mouse.x = e.clientX; mouse.y = e.clientY; mouse.over = true; drag = { x: e.clientX, y: e.clientY, moved: false, button: e.button }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => { if (walking) { if (field && (locked() || look)) { const dx = locked() ? e.movementX : e.clientX - look!.x, dy = locked() ? e.movementY : e.clientY - look!.y, k = locked() ? 0.0022 : 0.005; if (locked() && (Math.abs(dx) > 500 || Math.abs(dy) > 500 || fresh)) { fresh = false; return; } /* browsers can report one big jump when they capture the mouse */ if (look) look = { x: e.clientX, y: e.clientY }; field.body.yaw -= dx * k; field.body.pitch = Math.max(-1.45, Math.min(1.45, field.body.pitch - dy * k)); } return; } mouse.x = e.clientX; mouse.y = e.clientY; mouse.over = dirty = true; if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (!drag.moved && Math.hypot(dx, dy) > 6) drag.moved = true; if (drag.moved) { const k = scene.zoom / innerHeight; scene.pan(-dx * k, -dy * k * 1.215); drag.x = e.clientX; drag.y = e.clientY; } } });
canvas.addEventListener('pointerup', e => { look = null; if (walking) return; const d = drag; drag = null; if (!d || d.moved) return; refresh(); if (d.button === 2) cancel(); else if (d.button === 0) click(e.shiftKey); });
canvas.addEventListener('pointerleave', () => { if (walking) return; mouse.over = false; refresh(); }); canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('wheel', e => { e.preventDefault(); if (walking) return; const a = scene.pick(e.clientX, e.clientY); scene.setZoom(scene.zoom * Math.exp(Math.sign(e.deltaY) * Math.min(0.22, Math.abs(e.deltaY) * 0.0016))); const b = scene.pick(e.clientX, e.clientY); scene.pan(a.x - b.x, a.y - b.y); }, { passive: false });
addEventListener('resize', () => scene.resize()); addEventListener('blur', () => keys.clear());
addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
addEventListener('keydown', e => {
  const k = e.key.toLowerCase(); if (ui.busy) { if (k === 'escape') ui.close(); return; } if (e.ctrlKey || e.metaKey || e.altKey) return; const field_ = typing(); keys.add(k); if (k === 'tab') { e.preventDefault(); setWalk(!walking); return; }
  if (walking && field) { if (k === ' ') { e.preventDefault(); jump = true; } else if (k === 'c') field.third = !field.third; else if (k === 'e') { const l = !field.body.climbing && field.body.nearLadder(field.site), t = field.aim(); if (field.job(world)?.near || field.fight(world)?.near) { /* held, handled each frame */ } else if (field.usable()) { if (field.use() === 'console') setWalk(false); } else if (l) field.body.grab(l); else if (t) { select(t); if (locked()) document.exitPointerLock(); canvas.style.cursor = 'default'; } } else if (k === 'r' && field.driving) { const c = field.traffic.car; if (c.kind === 'fireengine' && !e.repeat) c.water = !c.water; } else if (k === 'n') tourStep(1); else if (k === 'b') tourStep(-1); else if (k === 'g' && tour) field.spawn(world, world.byId(tour.list[tour.at])); else if (k === 'h') tour = null; else if (k === 'v') ui_xray(); else if (k === 'f') { if (locked()) document.exitPointerLock(); ui.finance(); } else if (k === 'escape') select(null); return; }
  if (k === ' ') { e.preventDefault(); (document.activeElement as HTMLElement)?.blur(); speed = speed ? 0 : last; } else if (k === 'escape') cancel(); else if (k === 'r' && tool) { rot = (rot + 1) % 4; refresh(); } else if (k === 'delete' || k === 'x') remove(); else if (k === 'v') scene.xray = !scene.xray; else if (k === 'f') ui.finance(); else if (!field_) { const i = '1234567890-='.indexOf(k), u = i >= 0 ? UNITS[i] : null; if (u && world.canBuild(u.type) && world.cash >= u.cost) setTool(u.type); }
});

const ui_xray = () => { scene.xray = !scene.xray; if (field) field.xray = scene.xray; };
let prev = performance.now(), owed = 0, uiAt = 0, saveAt = prev;
function loop(now: number) {
  if (gov.frame((now - prev) / 1000)) useQuality(); const dt = Math.min(0.1, (now - prev) / 1000); prev = now; if (!ui.busy) { owed += dt * speed * TICKS_PER_DAY / SECONDS_PER_DAY; const until = performance.now() + 14; while (owed >= 1) { world.step(); owed--; if (performance.now() > until) { owed = 0; break; } } }
  // A new fire drops the game to normal speed, so there is time to react.
  { const last = world.disasters.at(-1)?.id ?? 0; if (last > alarm && speed > 1 && !viewing) speed = 1; alarm = last; }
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
document.getElementById('loading')?.remove();
(window as any).game = { get world() { return world; }, get field() { return field; }, walk: setWalk, act, quality: (q: any) => { gov.set(q); useQuality(); }, get tour() { return tour; }, ignite, rupture, repair, scene, start, ui, run: (days: number) => { for (let i = 0; i < days * TICKS_PER_DAY; i++) world.step(); }, select };
if (import.meta.env.MODE === 'drill') void import('./ui/drill').then(d => { start('complex'); for (let i = 0; i < TICKS_PER_DAY; i++) world.step(); ui.close(); d.drillPanel(() => world, () => (sel && !('path' in sel) ? sel : null), m => { if (!walking) { scene.focus.set(m.x + 2, 0, m.y + 2); scene.setZoom(Math.min(scene.zoom, 26)); } }); });
useQuality(); ui.menu(); requestAnimationFrame(loop);
