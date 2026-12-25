/**
 * Fires, explosions, and gas releases, and how they grow from smaller problems.
 *
 * Nothing starts without a warning. A leak is reported when it opens, again when vapor builds up, and only then catches
 * fire. A unit pushed too hard shows its stress, is reported twice, and only then fails. Every fire can be stopped before
 * it explodes. No graphics here, and all chance comes from the world's own random numbers, so co-op copies agree.
 */
import { draw, mass, props, vol } from './material';
import { unit } from './units';
import { DT, Incident, Link, Machine, World, buildDays } from './world';

export type DisasterKind = 'jet' | 'fire' | 'tank' | 'gas';
export interface Disaster {
  id: number; kind: DisasterKind;
  /** The unit on fire, or 0 when it is a pipe. */
  machine: number;
  /** The burning pipe and the place along it, or 0. */
  link: number; cell: number;
  /** Size, 0 to 1. It is out at 0. */
  heat: number;
  /** How close it is to exploding, 0 to 1. */
  boom: number; blown: boolean; since: number;
  /** Day the fire crew arrives, or 0. */
  crew: number;
  /** A player is spraying it right now. */
  hose: boolean;
  /** Practice: a real flame to spray at, but it costs nothing and harms nothing. */
  drill?: boolean;
}
/** Something that just blew up. The views play it once. */
export interface Blast { id: number; kind: 'unit' | 'boilover' | 'flash'; machine: number; link: number; cell: number; t: number }

export const FIRE_CREW_COST = 150, FIRE_CREW_DAYS = 0.12, GAS_FINE = 200;
/** Days from opening for a leak to warn, then to ignite. One day is a minute at normal speed. */
export const LEAK_WARN = 0.6, LEAK_IGNITE = 1.1;
/** Fires reach a neighbor when the gap between them is smaller than this, in tiles. */
export const REACH = 3;
const GROW = 0.9, HOSE = 5, CREW = 2.6, BOOM_AT = 0.55, BOOM_DAYS = 0.7, STORE = new Set(['tank', 'dock', 'terminal', 'flare', 'blender']);

export const burning = (w: World, m: Machine) => w.disasters.find(d => d.machine === m.id);
/** Units that are on fire, damaged, or being repaired do not run. */
export const down = (w: World, m: Machine) => m.damage > 0 || !!burning(w, m);
const real = (w: World) => w.disasters.some(d => !d.drill);
export const repairCost = (m: Machine) => Math.max(20, Math.round((unit(m.type).cost * 0.45 * m.damage) / 10) * 10);
export const repairDays = (m: Machine) => buildDays(m.type) * 0.5;

/** What is pushing a unit toward failure, and how fast, in stress per day. */
export function strainOn(m: Machine): { rate: number; why: string } | null {
  if (m.util < 0.3) return null;
  const load = Number(m.set.load ?? 0), over = (v: number, from: number, to: number) => Math.max(0, (v - from) / (to - from));
  if (m.type === 'tank') return m.util > 0.97 ? { rate: 0.35, why: 'It is full to the brim. Open the outlet or slow what fills it.' } : null;
  if (STORE.has(m.type)) return null;
  const all = [
    { rate: over(load, 110, 120) * 0.45, why: 'Throughput is above 110%. Turn it down.' },
    { rate: m.type === 'fcc' ? over(Number(m.set.t), 1030, 1060) * 0.45 : 0, why: 'The reactor is above 1030°F. Turn it down.' },
    { rate: m.type === 'reformer' && !m.offline ? over(m.age, 1.3, 2) * 0.4 : 0, why: 'The catalyst is long spent. Regenerate it.' },
  ].sort((a, b) => b.rate - a.rate)[0];
  return all.rate > 0 ? all : null;
}
/** Empty tiles between two units, 0 when they touch. */
function gap(w: World, a: Machine, b: Machine) {
  const p = w.size(unit(a.type), a.rot), q = w.size(unit(b.type), b.rot);
  return Math.hypot(Math.max(0, a.x - b.x - q.w, b.x - a.x - p.w), Math.max(0, a.y - b.y - q.h, b.y - a.y - p.h));
}
function near(w: World, x: number, y: number) {
  let best: Machine | null = null, d = REACH;
  for (const m of w.machines) { const s = w.size(unit(m.type), m.rot), e = Math.hypot(Math.max(0, m.x - x, x - m.x - s.w), Math.max(0, m.y - y, y - m.y - s.h)); if (e < d && m.built >= 1) { d = e; best = m; } }
  return best;
}
const lineName = (w: World, l: Link) => `${unit(w.byId(l.a).type).outs[l.ap].name} line`;
export function describeDisaster(w: World, d: Disaster): string {
  if (d.machine) { const n = unit(w.byId(d.machine).type).name; return d.kind === 'gas' ? `Toxic gas release at the ${n}` : d.kind === 'tank' ? 'Tank fire' : `${n} on fire`; }
  const l = w.links.find(l => l.id === d.link)!; return d.kind === 'gas' ? `Toxic gas escaping from the ${lineName(w, l)}` : `Jet fire on the ${lineName(w, l)}`;
}
/** Set a unit alight. Alkylation and sulfur units release toxic gas first. */
export function ignite(w: World, m: Machine, kind: DisasterKind = m.type === 'tank' ? 'tank' : m.type === 'sulfur' || m.type === 'alky' ? 'gas' : 'fire'): Disaster | null {
  if (burning(w, m) || m.built < 1) return null; return begin(w, { kind, machine: m.id, link: 0, cell: 0 });
}
/** Set a pipe alight, or let sour gas escape from it. The leak that caused it is replaced. */
export function rupture(w: World, l: Link, cell = Math.floor(l.path.length / 2), kind: DisasterKind = props(l.sample).h2s > 0.02 ? 'gas' : 'jet'): Disaster | null {
  if (w.disasters.some(d => d.link === l.id)) return null; w.incidents = w.incidents.filter(i => i.link !== l.id); return begin(w, { kind, machine: 0, link: l.id, cell });
}
/** Practice for whoever fights fires: a small flame on the longest pipe. */
export function drillFire(w: World): Disaster | string {
  if (w.drilling) return 'Finish the drill that is running first';
  const l = w.links.filter(l => l.path.length >= 4 && !w.incidents.some(i => i.link === l.id) && !w.disasters.some(d => d.link === l.id)).sort((a, b) => b.path.length - a.path.length)[0]; if (!l) return 'Build a unit with some pipes first';
  const d: Disaster = { id: w.nextId++, kind: 'jet', machine: 0, link: l.id, cell: Math.floor(l.path.length / 2), heat: 0.5, boom: 0, blown: false, since: w.day, crew: 0, hose: false, drill: true }; w.disasters.push(d); w.say(`Drill: ${describeDisaster(w, d)}.`); return d;
}
function begin(w: World, at: Pick<Disaster, 'kind' | 'machine' | 'link' | 'cell'>): Disaster {
  const d: Disaster = { ...at, id: w.nextId++, heat: 0.25, boom: 0, blown: false, since: w.day, crew: 0, hose: false }; w.disasters.push(d); if (d.machine) w.incidents = w.incidents.filter(i => i.machine !== d.machine); w.surge = Math.max(w.surge, d.kind === 'jet' ? 0.5 : 1);
  w.say(`${describeDisaster(w, d)}! ${d.kind === 'gas' ? 'Knock the cloud down with water' : 'Put it out'} before it ${d.kind === 'jet' ? 'spreads' : 'explodes'}.`, 'warn'); return d;
}
export function sendFireCrew(w: World, id: number): true | string {
  const d = w.disasters.find(d => d.id === id); if (!d) return 'It is already out'; if (d.crew) return 'A fire crew is already on the way';
  if (d.drill) { d.crew = w.day + FIRE_CREW_DAYS; return true; }
  if (w.cash < FIRE_CREW_COST) return `Not enough cash: a fire crew costs $${FIRE_CREW_COST}k`; w.book('opex', -FIRE_CREW_COST); d.crew = w.day + FIRE_CREW_DAYS; return true;
}
export function repair(w: World, m: Machine): true | string {
  if (m.mend > 0) return 'Drones are already repairing it'; if (burning(w, m)) return 'Put the fire out first'; if (!m.damage) return 'It is not damaged';
  const c = repairCost(m); if (w.cash < c) return `Not enough cash: this repair costs $${c}k`; w.book('opex', -c); m.mend = 1e-6; return true;
}
/** A reason a unit or pipe cannot be taken away right now. */
export function pinned(w: World, o: Machine | Link): string | null {
  const ls = 'path' in o ? [o] : w.links.filter(l => l.a === o.id || l.b === o.id);
  return (!('path' in o) && burning(w, o)) || w.disasters.some(d => ls.some(l => l.id === d.link)) ? 'Put the fire out first' : null;
}
function explode(w: World, d: Disaster, m: Machine) {
  const kind = d.kind === 'tank' ? 'boilover' : d.kind === 'gas' ? 'flash' : 'unit';
  w.blasts.push({ id: w.nextId++, kind, machine: m.id, link: 0, cell: 0, t: w.tick }); if (w.blasts.length > 6) w.blasts.shift();
  d.blown = true; d.boom = 0; d.heat = 0.8; w.surge = 1; m.damage = kind === 'flash' ? Math.max(m.damage, 0.6) : 1; if (d.kind === 'gas') d.kind = 'fire';
  w.say(kind === 'boilover' ? 'Boilover! Burning oil erupted from the tank.' : `Explosion at the ${unit(m.type).name}!`, 'warn');
  for (const o of w.machines) if (o !== m && o.built >= 1) { const g = gap(w, m, o); if (g < REACH + 1) stress(w, o, 0.4 * (1 - g / (REACH + 1))); }
}
function stress(w: World, m: Machine, by: number, why = 'Heat from a nearby fire.') {
  if (burning(w, m) || m.damage > 0 || m.built < 1) return; const was = m.strain; m.strain = Math.min(1, m.strain + by); const name = unit(m.type).name;
  if (was < 0.4 && m.strain >= 0.4) w.say(`${name} is under stress. ${why}`, 'warn');
  if (was < 0.8 && m.strain >= 0.8) w.say(`${name} is close to failing! ${why}`, 'warn');
  if (m.strain >= 1) { m.strain = 0; ignite(w, m); }
}
/** Runs every tick. */
export function stepDisasters(w: World) {
  w.surge = Math.max(0, w.surge - DT * 1.6);
  if (w.surge > 0 && w.machines.some(m => m.type === 'flare' && m.built >= 1)) w.book('fines', -60 * w.surge * DT);
  // Early warnings: neglected leaks, and units pushed past their limits.
  if (w.hazards && (w.sandbox || w.goal >= 1)) {
    for (const i of w.incidents.slice()) leakAges(w, i);
    for (const m of w.machines) { const s = strainOn(m); if (s) stress(w, m, s.rate * DT, s.why); }
  }
  for (const m of w.machines) {
    if (m.mend > 0) { m.mend = Math.min(1, m.mend + DT / repairDays(m)); if (m.mend >= 1) { m.mend = m.damage = m.strain = 0; w.say(`${unit(m.type).name} is repaired and starting up.`, 'good'); } }
    else if (m.strain > 0 && !strainOn(m) && !real(w)) m.strain = Math.max(0, m.strain - DT * 0.5);
  }
  for (const d of w.disasters.slice()) stepOne(w, d);
}
function leakAges(w: World, i: Incident) {
  if (i.kind !== 'leak' || i.crew || i.drill) return; const l = w.links.find(l => l.id === i.link); if (!l) return;
  // An idle pipe has nothing to burn, so its clock stands still.
  if (l.flow < 0.3) { i.since += DT; return; } const age = w.day - i.since;
  if (age >= LEAK_WARN && !i.warned) { i.warned = true; w.say(`Vapor is building up around the leak on the ${lineName(w, l)}. It could ignite.`, 'warn'); }
  if (age >= LEAK_IGNITE) rupture(w, l, i.cell);
}
function stepOne(w: World, d: Disaster) {
  const m = d.machine ? w.byId(d.machine) : null, l = d.link ? w.links.find(l => l.id === d.link) : null; if (!m && !l) { w.disasters = w.disasters.filter(x => x !== d); return; }
  const wet = (d.hose ? HOSE : 0) + (d.crew && w.day >= d.crew ? CREW : 0);
  let limit = d.blown ? 0.8 : 1; if (d.drill) limit = 0.8; else if (l) limit = l.flow > 0.3 ? 1 : 0.35; if (d.kind === 'tank' && vol(m!.ins[0].m) < 1) limit = 0;
  d.heat += (wet ? -wet * 0.8 : d.heat < limit ? GROW : -GROW) * DT; if (!wet && d.heat > limit - GROW * DT * 2 && d.heat < limit + GROW * DT * 2 && limit) d.heat = limit;
  if (d.kind === 'gas') w.book('fines', -GAS_FINE * d.heat * DT);
  if (m) {
    if (d.kind !== 'gas') m.damage = Math.min(1, m.damage + d.heat * DT * 0.6);
    if (d.kind === 'tank') { const v = Math.min(vol(m.ins[0].m), 45 * d.heat * DT); if (v > 0) { const x = draw(m.ins[0].m, v); w.stats.lostMass += mass(x); } }
    if (d.kind !== 'gas') for (const o of w.machines) if (o !== m) { const g = gap(w, m, o); if (g < REACH) stress(w, o, 0.7 * d.heat * (1 - g / REACH) * DT); }
  }
  // Pressure builds while the fire is large, and falls as water cools it.
  const canBlow = !d.blown && !d.drill && !(d.kind === 'tank' && vol(m!.ins[0].m) < 12);
  const was = d.boom; d.boom = canBlow && d.heat > BOOM_AT && !wet ? d.boom + DT / BOOM_DAYS : Math.max(0, d.boom - DT * 2);
  if (d.boom > 0.5 && was <= 0.5) w.say(m ? `${describeDisaster(w, d)}: it is about to explode!` : `${describeDisaster(w, d)}: it is about to spread!`, 'warn');
  if (d.boom >= 1) {
    if (m) explode(w, d, m);
    else { const c = l!.path[Math.min(d.cell, l!.path.length - 1)], o = near(w, c.x + 0.5, c.y + 0.5); d.blown = true; d.boom = 0; if (d.kind === 'gas') { d.kind = 'jet'; w.blasts.push({ id: w.nextId++, kind: 'flash', machine: 0, link: l!.id, cell: d.cell, t: w.tick }); if (w.blasts.length > 6) w.blasts.shift(); } if (o && !burning(w, o) && o.damage <= 0) ignite(w, o); }
  }
  if (d.heat <= 0) {
    w.disasters = w.disasters.filter(x => x !== d); if (d.drill) { w.say('Fire out. That ends the drill.', 'good'); return; } if (m && d.kind === 'gas') m.damage = Math.max(m.damage, 0.15);
    w.say(m ? `${unit(m.type).name}: ${d.kind === 'gas' ? 'the gas cloud is gone' : 'the fire is out'}. It needs repairs before it can run.` : `${d.kind === 'gas' ? 'Gas release' : 'Jet fire'} stopped and the pipe is sealed.`, 'good');
  }
}
/** Status of a unit that cannot run. */
export function downText(w: World, m: Machine): string {
  const d = burning(w, m); return d ? (d.kind === 'gas' ? 'Releasing toxic gas' : 'On fire') : m.mend > 0 ? `Drones repairing, ${Math.floor(m.mend * 100)}%` : 'Damaged. Needs repairs';
}
