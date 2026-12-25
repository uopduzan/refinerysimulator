import { CRUDES, PRODUCTS, SLOP_PRICE, productById } from './data';
import { Blast, Disaster, down, downText, rupture, stepDisasters } from './disaster';
import { GOALS } from './goals';
import { Material, add, draw, empty, mass, props, scaled, vol } from './material';
import { Cell, Use, dirOf, masks, route } from './route';
import { PortDef, UnitDef, unit } from './units';

export const W = 96, HT = 60, TICKS_PER_DAY = 600, DT = 1 / TICKS_PER_DAY, PIPE_CAP = 60, PIPE_COST = 2;
const SAVE_VERSION = 1;
export interface Buf { m: Material; cap: number }
export type Level = 'ok' | 'warn' | 'bad' | 'idle';
export interface Machine {
  id: number; type: string; x: number; y: number; rot: number; set: Record<string, number | string | boolean>;
  ins: Buf[]; outs: Buf[]; inFlow: number[]; outFlow: number[]; age: number; offline: number; util: number;
  level: Level; text: string; limit: string;
  /** Construction progress, 0 to 1. */
  built: number;
  /** Stress toward failure, fire damage, and repair progress, each 0 to 1. */
  strain: number; damage: number; mend: number;
}
/**
 * Something that needs a person. On a pipe: a leak or a stuck valve. On a unit: burners that went out, or a feed pump that tripped.
 * `link` is 0 for trouble on a unit. Fires are in disaster.ts. A drill costs nothing and changes nothing in the plant.
 */
export interface Incident { id: number; kind: 'leak' | 'valve' | 'furnace' | 'pump'; link: number; cell: number; since: number; cap: number; crew: number; machine?: number; warned?: boolean; drill?: boolean }
/** Units with a fired heater, and units with a feed pump. */
export const FIRED = ['cdu', 'vacuum', 'reformer', 'hydrotreater'], PUMPED = ['cdu', 'vacuum', 'reformer', 'hydrotreater', 'fcc', 'alky', 'gasplant'];
export const CREW_COST = 60, CREW_DAYS = 0.5, LEAK_FINE = 40;
export const buildDays = (type: string) => 0.2 + unit(type).cost / 1200;
export interface Link { id: number; a: number; ap: number; b: number; bp: number; path: Cell[]; flow: number; sample: Material; overflow?: boolean }
export interface Port { machine: Machine; index: number; out: boolean; def: PortDef; x: number; y: number; dir: number; key: string }
export interface Contract { product: string; volume: number; done: number; due: number; bonus: number; accepted: boolean; offeredUntil: number }
export interface Message { t: number; text: string; level: 'info' | 'warn' | 'good' }
type Ledger = Record<string, number>;
const cashKinds = ['sales', 'crude', 'opex', 'fines'];

export class World {
  tick = 0; cash = 4500; creditLimit = 1500; nextId = 1; seed = 7; sandbox = false;
  machines: Machine[] = []; links: Link[] = []; messages: Message[] = [];
  price: Record<string, number> = {}; crudePrice: Record<string, number> = {}; sellRate: Record<string, number> = {};
  history: Record<string, number[]> = {};
  today: Ledger = {}; days: Ledger[] = []; soldToday: Record<string, { v: number; money: number }> = {}; soldLast: Record<string, { v: number; money: number }> = {};
  stats = { sold: {} as Record<string, number>, crude: {} as Record<string, number>, flared: 0, sulfur: 0, cracked: 0, lostMass: 0, madeMass: 0 };
  goal = 0; unlocked = new Set<string>(['terminal', 'cdu', 'dock', 'tank', 'flare']); contract: Contract | null = null;
  version = 0;
  incidents: Incident[] = []; private lastIncident = 0;
  disasters: Disaster[] = []; blasts: Blast[] = [];
  /** Emergency flaring after a unit trips, 0 to 1. */
  surge = 0;
  /** Hazards are off in tests and examples unless switched on. `instant` skips construction time. */
  hazards = false; instant = false;
  /** Smoothed operating profit, $k per day. */
  rate = 0; private tickOp = 0;

  constructor(seed = 7) {
    this.seed = seed;
    for (const p of PRODUCTS) { this.price[p.id] = p.price; this.history[p.id] = [p.price]; this.sellRate[p.id] = 0; }
    for (const c of CRUDES) { this.crudePrice[c.id] = c.price; this.history[c.id] = [c.price]; }
  }
  get day() { return this.tick / TICKS_PER_DAY; }
  get hour() { return ((this.day + 0.3) % 1) * 24; }
  rand() { this.seed = (this.seed + 0x6d2b79f5) | 0; let t = Math.imul(this.seed ^ (this.seed >>> 15), 1 | this.seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  say(text: string, level: Message['level'] = 'info') { this.messages.push({ t: this.day, text, level }); if (this.messages.length > 60) this.messages.shift(); }
  book(kind: string, money: number) { this.cash += money; if (cashKinds.includes(kind)) this.tickOp += money; this.today[kind] = (this.today[kind] ?? 0) + money; }
  /** Price after the discount you cause by flooding the market. */
  netPrice(id: string) { const p = productById(id)!; return this.price[id] * (1 - 0.25 * Math.min(1, this.sellRate[id] / p.depth)); }
  slopPrice(m: Material) { return props(m).gas > 0.6 ? 6 : SLOP_PRICE; }
  sell(id: string, v: number, price: number) {
    this.book('sales', v * price); this.stats.sold[id] = (this.stats.sold[id] ?? 0) + v;
    const t = (this.soldToday[id] ??= { v: 0, money: 0 }); t.v += v; t.money += v * price; this.tickSold[id] = (this.tickSold[id] ?? 0) + v;
    const c = this.contract; if (c?.accepted && c.product === id) c.done += v;
  }
  private tickSold: Record<string, number> = {};

  // ---- building ----
  size(def: UnitDef, rot: number) { return rot % 2 ? { w: def.h, h: def.w } : { w: def.w, h: def.h }; }
  private spin(def: UnitDef, rot: number, p: PortDef) {
    let { x, y, dx, dy } = p, w = def.w, h = def.h;
    for (let i = 0; i < rot; i++) { [x, y] = [h - 1 - y, x]; [dx, dy] = [-dy, dx]; [w, h] = [h, w]; }
    return { x, y, dir: dirOf(dx, dy) };
  }
  portsAt(m: Machine): Port[] {
    const def = unit(m.type), mk = (out: boolean) => (p: PortDef, index: number): Port => {
      const s = this.spin(def, m.rot, p); return { machine: m, index, out, def: p, x: m.x + s.x, y: m.y + s.y, dir: s.dir, key: `${m.id}${out ? 'o' : 'i'}${index}` };
    };
    return [...def.ins.map(mk(false)), ...def.outs.map(mk(true))];
  }
  ports(): Port[] { return this.machines.flatMap(m => this.portsAt(m)); }
  machineAt(x: number, y: number) { return this.machines.find(m => { const s = this.size(unit(m.type), m.rot); return x >= m.x && y >= m.y && x < m.x + s.w && y < m.y + s.h; }); }
  linkAt(x: number, y: number) { return this.links.find(l => l.path.some(c => c.x === x && c.y === y)); }
  byId(id: number) { return this.machines.find(m => m.id === id)!; }
  canBuild(type: string) { return this.sandbox || this.unlocked.has(type); }
  /** Returns a reason the spot is not usable, or null. */
  siteProblem(type: string, x: number, y: number, rot = 0): string | null {
    const s = this.size(unit(type), rot);
    if (x < 1 || y < 1 || x + s.w > W - 1 || y + s.h > HT - 1) return 'Outside the site';
    const hit = (cx: number, cy: number) => cx >= x && cy >= y && cx < x + s.w && cy < y + s.h;
    for (const m of this.machines) { const o = this.size(unit(m.type), m.rot); if (x < m.x + o.w && m.x < x + s.w && y < m.y + o.h && m.y < y + s.h) return 'Something is already here'; }
    if (this.links.some(l => l.path.some(c => hit(c.x, c.y)))) return 'A pipe is in the way';
    if (this.ports().some(p => hit(p.x, p.y))) return 'This would block a connection point';
    const ghost = { id: -1, type, x, y, rot } as Machine;
    if (this.portsAt(ghost).some(p => this.machineAt(p.x, p.y))) return 'Leave a gap for the connection points';
    return null;
  }
  build(type: string, x: number, y: number, rot = 0): Machine | string {
    const def = unit(type);
    if (!this.canBuild(type)) return `${def.name} is not unlocked yet`;
    const bad = this.siteProblem(type, x, y, rot); if (bad) return bad;
    if (this.cash < def.cost) return `Not enough cash: this costs $${def.cost}k`;
    const cap = Math.max(0.6, def.cap * 0.08), buf = (): Buf => ({ m: empty(), cap });
    const m: Machine = { id: this.nextId++, type, x, y, rot, set: Object.fromEntries(def.controls.map(c => [c.key, c.def])), ins: def.ins.map(buf), outs: def.outs.map(buf), inFlow: def.ins.map(() => 0), outFlow: def.outs.map(() => 0), age: 0, offline: 0, util: 0, level: 'idle', text: 'Not connected', limit: '', built: this.instant ? 1 : 0, strain: 0, damage: 0, mend: 0 };
    if (type === 'terminal') m.set.crude = 'light';
    if (type === 'reformer') m.set.auto = false;
    if (type === 'blender') m.set.mix = false;
    if (type === 'dock') { m.set.product = ''; m.set.auto = true; m.ins[0].cap = 4; }
    if (type === 'tank') { m.outs[0] = m.ins[0] = { m: empty(), cap: 150 }; m.set.open = true; }
    this.machines.push(m); this.cash -= def.cost; this.today.build = (this.today.build ?? 0) - def.cost; this.version++;
    this.clearPorts(m);
    return m;
  }
  /** Pipes that cross a new unit's connection points move out of the way. */
  private clearPorts(m: Machine) {
    const D = [[1, 0], [0, 1], [-1, 0], [0, -1]], spots = this.portsAt(m).flatMap(p => [{ x: p.x, y: p.y }, { x: p.x + D[p.dir][0], y: p.y + D[p.dir][1] }]);
    for (const l of this.links.filter(l => l.path.some(c => spots.some(p => p.x === c.x && p.y === c.y)))) {
      const a = this.portsAt(this.byId(l.a)).find(p => p.out && p.index === l.ap)!, b = this.portsAt(this.byId(l.b)).find(p => !p.out && p.index === l.bp)!, all = this.links;
      this.links = all.filter(x => x !== l); const path = this.plan(a, b); this.links = all;
      if (typeof path === 'string') continue;
      const cost = (path.length - l.path.length) * PIPE_COST; this.cash -= cost; this.today.build = (this.today.build ?? 0) - cost; l.path = path; const i = this.incidents.find(i => i.link === l.id), fire = this.disasters.find(d => d.link === l.id); l.id = this.nextId++; if (fire) { fire.link = l.id; fire.cell = Math.min(fire.cell, path.length - 1); } if (i) { i.link = l.id; i.cell = Math.min(i.cell, path.length - 1); }
    }
  }
  /** 80% of a unit's cost comes back; pipes are refunded in full. */
  remove(m: Machine) {
    for (const l of this.links.filter(l => l.a === m.id || l.b === m.id)) this.unlink(l);
    this.incidents = this.incidents.filter(i => i.machine !== m.id);
    this.machines = this.machines.filter(x => x !== m); this.disasters = this.disasters.filter(d => d.machine !== m.id); const back = unit(m.type).cost * (m.built < 1 ? 1 : 0.8) * (1 - m.damage * 0.6); this.cash += back; this.today.build = (this.today.build ?? 0) + back; this.version++;
  }
  uses(x: number, y: number): Use[] {
    const r: Use[] = [];
    for (const l of this.links) for (let i = 0; i < l.path.length; i++) if (l.path[i].x === x && l.path[i].y === y) r.push({ link: l.id, mask: this.linkMask(l)[i], a: `${l.a}o${l.ap}`, b: `${l.b}i${l.bp}` });
    return r;
  }
  private maskCache = new WeakMap<Link, number[]>();
  private linkMask(l: Link) {
    let k = this.maskCache.get(l);
    if (!k) { const a = this.portsAt(this.byId(l.a)).find(p => p.out && p.index === l.ap)!, b = this.portsAt(this.byId(l.b)).find(p => !p.out && p.index === l.bp)!; k = masks(l.path, a.dir, (b.dir + 2) % 4); this.maskCache.set(l, k); }
    return k;
  }
  plan(a: Port, b: Port): Cell[] | string {
    if (!a.out || b.out) return 'Connect an output (orange) to an input (blue)';
    if (a.machine === b.machine) return 'Pick a different unit';
    if (this.links.some(l => l.a === a.machine.id && l.ap === a.index && l.b === b.machine.id && l.bp === b.index)) return 'Already connected';
    if (b.def.gas && !a.def.gas && a.machine.type !== 'tank') return `${b.def.name} needs gas, and this pipe carries liquid`;
    const uses = new Map<number, Use[]>(), stubs = new Map<number, string[]>(), solid = new Set<number>(), k = (x: number, y: number) => y * W + x;
    for (const l of this.links) { const ms = this.linkMask(l); l.path.forEach((c, i) => { const key = k(c.x, c.y); (uses.get(key) ?? uses.set(key, []).get(key)!).push({ link: l.id, mask: ms[i], a: `${l.a}o${l.ap}`, b: `${l.b}i${l.bp}` }); }); }
    const fronts = new Set<number>(), D = [[1, 0], [0, 1], [-1, 0], [0, -1]];
    for (const p of this.ports()) { if (p.key !== a.key && p.key !== b.key) fronts.add(k(p.x + D[p.dir][0], p.y + D[p.dir][1])); const key = k(p.x, p.y); (stubs.get(key) ?? stubs.set(key, []).get(key)!).push(p.key); }
    for (const m of this.machines) { const s = this.size(unit(m.type), m.rot); for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) solid.add(k(m.x + x, m.y + y)); }
    return route({ w: W, h: HT, start: a, startDir: a.dir, end: b, endDir: (b.dir + 2) % 4, a: a.key, b: b.key, blocked: (x, y) => solid.has(k(x, y)), uses: (x, y) => uses.get(k(x, y)) ?? [], stub: (x, y) => stubs.get(k(x, y)) ?? [], front: (x, y) => fronts.has(k(x, y)) }) ?? 'No room for a pipe. Clear some space';
  }
  connect(a: Port, b: Port): Link | string {
    const path = this.plan(a, b); if (typeof path === 'string') return path;
    const cost = path.length * PIPE_COST; if (this.cash < cost) return `Not enough cash: this pipe costs $${cost}k`;
    const l: Link = { id: this.nextId++, a: a.machine.id, ap: a.index, b: b.machine.id, bp: b.index, path, flow: 0, sample: empty() };
    this.links.push(l); this.cash -= cost; this.today.build = (this.today.build ?? 0) - cost; this.version++;
    return l;
  }
  unlink(l: Link) { if (this.incidents.some(i => i.link === l.id)) { this.book('opex', -CREW_COST); this.incidents = this.incidents.filter(i => i.link !== l.id); } this.disasters = this.disasters.filter(d => d.link !== l.id); this.links = this.links.filter(x => x !== l); const c = l.path.length * PIPE_COST; this.cash += c; this.today.build = (this.today.build ?? 0) + c; this.version++; }
  regenerate(m: Machine) { if (m.offline > 0 || this.cash < 150) return false; m.offline = 1; this.book('opex', -150); return true; }

  // ---- running ----
  step() {
    this.tick++; this.tickSold = {}; this.tickOp = 0;
    for (const m of this.machines) { if (m.built < 1) this.construct(m); else if (down(this, m)) { m.util *= 0.97; m.level = 'bad'; m.limit = ''; m.text = downText(this, m); } else this.runMachine(m); }
    this.flow(); stepDisasters(this);
    for (const m of this.machines) this.book('opex', -unit(m.type).fixed * DT);
    for (const p of PRODUCTS) this.sellRate[p.id] += ((this.tickSold[p.id] ?? 0) / DT - this.sellRate[p.id]) * DT * 2;
    this.rate += (this.tickOp / DT - this.rate) * DT * 6;
    for (const i of this.incidents.slice()) { if (i.drill) { if (i.crew && this.day >= i.crew) this.fix(i.id, true); continue; } if (i.kind === 'leak') this.book('fines', -LEAK_FINE * DT); if (i.crew && this.day >= i.crew) this.fix(i.id, true); }
    if (this.tick % 25 === 0) { this.market(); if (this.hazards) this.trouble(); }
    if (this.tick % 50 === 0) { this.checkGoals(); this.watchJams(); }
    if (this.tick % TICKS_PER_DAY === 0) this.endDay();
  }
  private construct(m: Machine) {
    m.built = Math.min(1, m.built + DT / buildDays(m.type)); m.level = 'idle'; m.text = `Under construction, ${Math.floor(m.built * 100)}%`;
    if (m.built >= 1) this.say(`${unit(m.type).name} is built and ready to start.`, 'good');
  }
  /** Now and then, a running pipe needs attention. */
  private trouble() {
    if ((!this.sandbox && this.goal < 1) || this.incidents.length >= 2 || this.disasters.some(d => !d.drill) || this.day - this.lastIncident < 1.2 || this.rand() > 0.03) return;
    const busy = this.links.filter(l => l.flow > 0.5 && l.path.length >= 4 && !this.disasters.some(d => d.link === l.id) && !this.incidents.some(i => i.link === l.id)); if (busy.length < 4) return;
    const r = this.rand(), kind = r < 0.36 ? 'leak' : r < 0.58 ? 'valve' : r < 0.8 ? 'furnace' : 'pump', units = this.machines.filter(m => m.built >= 1 && !down(this, m) && !this.incidents.some(i => i.machine === m.id) && m.util > 0.1 && (kind === 'furnace' ? FIRED : PUMPED).includes(m.type));
    if ((kind === 'furnace' || kind === 'pump') && units.length) this.trip(units[Math.floor(this.rand() * units.length)], kind); else this.strike(busy[Math.floor(this.rand() * busy.length)], kind === 'valve' ? 'valve' : 'leak');
  }
  strike(l: Link, kind: Incident['kind']) {
    const cell = kind === 'valve' ? l.path.length - 1 : 1 + Math.floor(this.rand() * (l.path.length - 2)), i: Incident = { id: this.nextId++, kind, link: l.id, cell, since: this.day, cap: l.flow * 0.3, crew: 0 };
    this.incidents.push(i); this.lastIncident = this.day; this.say(`${this.describeIncident(i)}. Fix it on site for free, or send a crew.`, 'warn'); return i;
  }
  /** The burners or the feed pump of a unit stop. It limps along on a third of its feed. */
  trip(m: Machine, kind: 'furnace' | 'pump') {
    const i: Incident = { id: this.nextId++, kind, link: 0, cell: 0, machine: m.id, since: this.day, cap: Math.max(0.2, m.inFlow.reduce((a, b) => a + b, 0) * 0.33), crew: 0 };
    this.incidents.push(i); this.lastIncident = this.day; this.say(`${this.describeIncident(i)}. ${kind === 'furnace' ? 'Relight it' : 'Restart it'} on site for free, or send a crew.`, 'warn'); return i;
  }
  get drilling() { return this.incidents.some(i => i.drill) || this.disasters.some(d => d.drill); }
  /** Practice for the crew: nothing is damaged and nothing is lost. */
  drill(kind: Incident['kind']): Incident | string {
    if (this.drilling) return 'Finish the drill that is running first'; const m = this.machines.find(m => m.built >= 1 && (kind === 'furnace' ? FIRED : PUMPED).includes(m.type)), l = this.links.filter(l => l.path.length >= 4 && !this.incidents.some(i => i.link === l.id) && !this.disasters.some(d => d.link === l.id)).sort((a, b) => b.path.length - a.path.length)[0], before = this.lastIncident;
    if ((kind === 'furnace' || kind === 'pump') ? !m : !l) return 'Build a unit with some pipes first'; const say = this.messages.length, seed = this.seed, i = kind === 'furnace' || kind === 'pump' ? this.trip(m!, kind) : this.strike(l, kind); this.messages.length = Math.min(this.messages.length, say); i.drill = true; this.seed = seed; this.lastIncident = before; this.say(`Drill: ${this.describeIncident(i)}.`); return i;
  }
  describeIncident(i: Incident) { if (i.machine) { const n = unit(this.byId(i.machine).type).name; return i.kind === 'furnace' ? `Burners are out on the ${n}` : `Feed pump tripped on the ${n}`; } const l = this.links.find(l => l.id === i.link)!, a = this.byId(l.a), b = this.byId(l.b); return i.kind === 'leak' ? `Leak on the ${unit(a.type).outs[l.ap].name} line to the ${unit(b.type).name}` : `Stuck valve on the ${unit(a.type).outs[l.ap].name} line, at the ${unit(b.type).name}`; }
  sendCrew(id: number) { const i = this.incidents.find(i => i.id === id); if (!i || i.crew) return false; if (this.cash < CREW_COST) return false; this.book('opex', -CREW_COST); i.crew = this.day + CREW_DAYS; return true; }
  fix(id: number, crew = false) { const i = this.incidents.find(i => i.id === id); if (!i) return false; this.say(`${{ leak: 'Leak sealed', valve: 'Valve freed', furnace: 'Burners relit', pump: 'Pump running again' }[i.kind]}${crew ? ' by the crew' : ''}.`, 'good'); this.incidents = this.incidents.filter(x => x !== i); return true; }
  /** Follow a jam downstream to the unit that causes it. */
  jam(m: Machine): { at: Machine; text: string } | null {
    const seen = new Set<number>(); let cur = m;
    while (cur.limit && !seen.has(cur.id)) {
      seen.add(cur.id); const i = unit(cur.type).outs.findIndex(o => o.name === cur.limit), ls = this.links.filter(l => l.a === cur.id && l.ap === i);
      if (!ls.length) return { at: cur, text: `${cur.limit} from the ${unit(cur.type).name} has no pipe.` };
      const l = ls.find(l => { const b = this.byId(l.b).ins[l.bp]; return vol(b.m) > b.cap * 0.8; }) ?? ls[0], next = this.byId(l.b);
      if (next.built < 1) return { at: next, text: `The ${unit(next.type).name} is still being built.` };
      if (!next.limit) return { at: next, text: `The ${unit(next.type).name} cannot take all the ${cur.limit}. ${next.type === 'blender' ? 'Use more of it in the recipe, or add' : 'Add another unit, or run'} a second pipe to a dock set to Overflow only.` };
      cur = next;
    }
    return null;
  }
  private jammed = false;
  private watchJams() {
    const m = this.machines.find(m => m.type === 'cdu' && m.level === 'bad' && m.limit), j = m ? this.jam(m) : null;
    if (j && !this.jammed) this.say(`Crude unit stopped. ${j.text}`, 'warn'); this.jammed = !!j;
  }
  private runMachine(m: Machine) {
    const def = unit(m.type), ema = 0.03;
    if (m.offline > 0) { m.offline -= DT; if (m.offline <= 0) { m.offline = 0; m.age = 0; this.say('Reformer is back online with fresh catalyst.', 'good'); } }
    if (m.type === 'tank') { const v = vol(m.ins[0].m), f = v / 150; m.util = f; m.limit = ''; m.level = f > 0.97 ? 'warn' : v < 0.01 ? 'idle' : 'ok'; m.text = f > 0.97 ? 'Full' : v < 0.01 ? 'Empty' : m.set.open ? 'In service' : 'Outlet closed'; return; }
    const status = (level: Level, text: string, limit = '') => { m.level = level; m.text = text; m.limit = limit; };
    const p = def.plan!(m, DT, this);
    if (typeof p === 'string') { m.util += (0 - m.util) * ema; const calm = /^(Waiting|Standing|Sampling)/.test(p); if (!calm || m.util < 0.05) status(calm ? 'idle' : m.offline > 0 ? 'warn' : 'bad', p); return; }
    let s = 1, who = -1;
    p.outs.forEach((o, i) => { const v = vol(o); if (v > 1e-9) { const room = Math.max(0, m.outs[i].cap - vol(m.outs[i].m)) / v; if (room < s) { s = room; who = i; } } });
    const taken = p.take.reduce((a, b) => a + b, 0), made = p.outs.reduce((a, o) => a + vol(o), 0);
    if (s > 0) {
      p.take.forEach((v, i) => draw(m.ins[i].m, v * s)); p.outs.forEach((o, i) => add(m.outs[i].m, o, s)); p.commit?.(s);
      this.stats.lostMass += (p.lost ?? 0) * s; if (def.perKb) this.book('opex', -def.perKb * taken * s);
    }
    m.util += (((def.ins.length ? taken : made) * s) / (def.cap * DT) - m.util) * ema;
    const job = this.incidents.find(i => i.machine === m.id && !i.drill);
    if (job) status('warn', job.kind === 'furnace' ? 'Burners are out. Relight them on site' : 'Feed pump stopped. Restart it on site');
    else if (who >= 0 && s < 0.9) {
      const linked = this.links.some(l => l.a === m.id && l.ap === who), name = def.outs[who].name;
      if (!def.ins.length) status('ok', linked ? 'Supplying all your units can take' : 'Ready to connect');
      else if (m.util < 0.05) status('bad', linked ? `Stopped: ${name} is backed up` : `Stopped: ${name} has nowhere to go`, name);
      else status('warn', `Held back by ${name}`, name);
    } else if (p.note) status(/slop|spent|lost/i.test(p.note) ? 'bad' : 'warn', p.note);
    else status('ok', p.short ? 'Running, but could take more feed' : 'Running well');
  }
  private flow() {
    const cap = PIPE_CAP * DT, moved = new Map<number, number>(), left = new Map(this.links.map(l => [l.id, cap])), leaks = new Set<number>();
    for (const i of this.incidents) { if (i.drill) continue; if (i.kind === 'valve') left.set(i.link, i.cap * DT); else if (i.kind === 'leak') leaks.add(i.link); else { const ls = this.links.filter(l => l.b === i.machine); for (const l of ls) left.set(l.id, Math.min(left.get(l.id)!, (i.cap * DT) / ls.length)); } }
    const ruined = new Set(this.machines.filter(m => down(this, m)).map(m => m.id)), torn = new Set(this.disasters.filter(d => !d.drill).map(d => d.link));
    const outN = this.machines.map(m => m.outFlow.map(() => 0)), inN = this.machines.map(m => m.inFlow.map(() => 0)), at = new Map(this.machines.map((m, i) => [m.id, i]));
    const pass = (links: Link[]) => {
      const fan = new Map<string, number>(), want: [Link, number][] = [], demand = new Map<string, number>();
      for (const l of links) { const k = `${l.a}/${l.ap}`; fan.set(k, (fan.get(k) ?? 0) + 1); }
      for (const l of links) {
        const a = this.byId(l.a); if (a.type === 'tank' && (!a.set.open || ruined.has(a.id))) continue; if (ruined.has(l.b)) continue;
        const w = Math.min(left.get(l.id)!, vol(a.outs[l.ap].m) / fan.get(`${l.a}/${l.ap}`)!); if (w <= 1e-12) continue;
        want.push([l, w]); const k = `${l.b}/${l.bp}`; demand.set(k, (demand.get(k) ?? 0) + w);
      }
      const room = new Map<string, number>();
      for (const [l] of want) { const k = `${l.b}/${l.bp}`; if (!room.has(k)) { const b = this.byId(l.b).ins[l.bp]; room.set(k, Math.max(0, b.cap - vol(b.m))); } }
      for (const [l, w] of want) {
        const k = `${l.b}/${l.bp}`, v = w * Math.min(1, room.get(k)! / demand.get(k)!); if (v <= 1e-12) continue;
        const x = draw(this.byId(l.a).outs[l.ap].m, v); const kept = torn.has(l.id) ? 0.7 : leaks.has(l.id) ? 0.9 : 1; add(this.byId(l.b).ins[l.bp].m, x, kept); if (kept < 1) this.stats.lostMass += mass(x) * (1 - kept);
        for (let i = 0; i < x.length; i++) l.sample[i] = l.sample[i] * 0.97 + x[i];
        left.set(l.id, left.get(l.id)! - v); moved.set(l.id, (moved.get(l.id) ?? 0) + v); outN[at.get(l.a)!][l.ap] += v; inN[at.get(l.b)!][l.bp] += v;
      }
    };
    const spill = (l: Link) => l.overflow || this.byId(l.b).type === 'flare', normal = this.links.filter(l => !spill(l));
    pass(normal); pass(normal);
    // Flares and overflow pipes are relief valves: they open only when the source is nearly full.
    pass(this.links.filter(l => { if (!spill(l)) return false; const b = this.byId(l.a).outs[l.ap]; return vol(b.m) > b.cap * 0.7; }));
    for (const l of this.links) l.flow += ((moved.get(l.id) ?? 0) / DT - l.flow) * 0.05;
    this.machines.forEach((m, i) => { outN[i].forEach((v, j) => (m.outFlow[j] += (v / DT - m.outFlow[j]) * 0.05)); inN[i].forEach((v, j) => (m.inFlow[j] += (v / DT - m.inFlow[j]) * 0.05)); });
  }
  private market() {
    const walk = (now: number, base: number, wild: number) => now + (base - now) * 0.006 + base * wild * (this.rand() + this.rand() - 1);
    for (const p of PRODUCTS) this.price[p.id] = walk(this.price[p.id], p.price, 0.007);
    for (const c of CRUDES) this.crudePrice[c.id] = walk(this.crudePrice[c.id], c.price, 0.0045);
    if (this.tick % 150 === 0) for (const [k, v] of Object.entries({ ...this.price, ...this.crudePrice })) { const h = this.history[k]; h.push(v); if (h.length > 80) h.shift(); }
    const c = this.contract;
    if (c?.accepted) {
      if (c.done >= c.volume) { this.book('sales', c.bonus); this.say(`Contract filled. Bonus: $${c.bonus}k.`, 'good'); this.contract = null; }
      else if (this.day > c.due) { this.book('fines', -c.bonus * 0.3); this.say(`Contract missed. Penalty: $${(c.bonus * 0.3).toFixed(0)}k.`, 'warn'); this.contract = null; }
    } else if (c && this.day > c.offeredUntil) this.contract = null;
    else if (!c && this.goal >= 2 && this.rand() < 0.012) {
      const can = PRODUCTS.filter(p => (this.sellRate[p.id] ?? 0) > 1 && p.price > 50); if (!can.length) return;
      const p = can[Math.floor(this.rand() * can.length)], days = 4 + Math.floor(this.rand() * 4), volume = Math.max(10, Math.round(this.sellRate[p.id] * days * (0.9 + this.rand() * 0.6) / 5) * 5);
      this.contract = { product: p.id, volume, done: 0, due: days, bonus: Math.round(volume * p.price * 0.12 / 10) * 10, accepted: false, offeredUntil: this.day + 2 };
      this.say(`New contract offer: ${volume} kb of ${p.name}.`, 'info');
    }
  }
  acceptContract() { const c = this.contract; if (c && !c.accepted) { c.accepted = true; c.due += this.day; } }
  operating(l: Ledger) { return cashKinds.reduce((t, k) => t + (l[k] ?? 0), 0); }
  private endDay() { this.days.push(this.today); if (this.days.length > 30) this.days.shift(); this.today = {}; this.soldLast = this.soldToday; this.soldToday = {}; if (this.cash < 0) this.book('opex', this.cash * 0.01); }
  private checkGoals() {
    const g = GOALS[this.goal]; if (!g || this.sandbox) return;
    if (g.progress(this) >= 1) { this.goal++; this.cash += g.reward; g.unlock.forEach(u => this.unlocked.add(u)); this.version++; this.say(`Goal complete: ${g.title}. Reward: $${g.reward}k.${g.unlock.length ? ` Unlocked: ${g.unlock.map(u => unit(u).name).join(', ')}.` : ''}`, 'good'); }
  }

  /** Mass now sitting in buffers and tanks, used by the balance tests. */
  heldMass() { let t = 0; for (const m of this.machines) { for (const b of m.ins) t += mass(b.m); if (m.type !== 'tank') for (const b of m.outs) t += mass(b.m); } return t; }

  save(): string {
    const { tick, cash, creditLimit, nextId, seed, sandbox, price, crudePrice, sellRate, history, today, days, soldToday, soldLast, stats, goal, contract, messages, rate, incidents, lastIncident, disasters, blasts, surge, hazards, instant } = this;
    const buf = (b: Buf) => ({ cap: b.cap, m: Array.from(b.m) });
    return JSON.stringify({ v: SAVE_VERSION, tick, cash, creditLimit, nextId, seed, sandbox, price, crudePrice, sellRate, history, today, days, soldToday, soldLast, stats, goal, contract, messages, rate, incidents, lastIncident, disasters, blasts, surge, hazards, instant, unlocked: [...this.unlocked],
      machines: this.machines.map(m => ({ ...m, ins: m.ins.map(buf), outs: m.outs.map(buf) })), links: this.links.map(l => ({ ...l, sample: Array.from(l.sample) })) });
  }
  static load(json: string): World {
    const d = JSON.parse(json); if (d.v !== SAVE_VERSION) throw new Error('This save is from a different version');
    const w = new World(), { v: _v, unlocked, machines, links, ...rest } = d; Object.assign(w, rest); w.unlocked = new Set(unlocked);
    const buf = (b: { cap: number; m: number[] }): Buf => ({ cap: b.cap, m: new Float64Array(b.m) });
    w.machines = machines.map((m: any) => { const x = { ...m, built: m.built ?? 1, strain: m.strain ?? 0, damage: m.damage ?? 0, mend: m.mend ?? 0, ins: m.ins.map(buf), outs: m.outs.map(buf) }; if (x.type === 'tank') x.outs[0] = x.ins[0]; return x; });
    w.links = links.map((l: any) => ({ ...l, sample: new Float64Array(l.sample) }));
    for (const d of w.disasters) d.hose = false;
    // Older saves kept pipe fires among the incidents.
    for (const i of w.incidents.filter(i => (i.kind as string) === 'fire')) { w.incidents = w.incidents.filter(x => x !== i); const l = w.links.find(l => l.id === i.link); if (l && !i.drill) rupture(w, l, i.cell, 'jet'); } return w;
  }
}
export { scaled };
