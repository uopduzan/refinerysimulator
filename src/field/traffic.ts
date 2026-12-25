/** Trucks and people going about their work, and the vehicles you can drive. */
import * as THREE from 'three';
import { TILE } from './asset';
import type { Body, Site, Solid } from './body';
import { E, GH, GW, Layout, N, PAD, S, WE, at, rnd } from './layout';
import type { Clip } from './motion';
import { Person, WORKERS, lodAt } from './people';
import { rigs } from './rig';
import { Car, SPEC, Vehicle } from './vehicle';
export { Car } from './vehicle';

const DIRS = [[0, -1, N], [1, 0, E], [0, 1, S], [-1, 0, WE]] as const, open = (l: Layout, x: number, y: number, d: number) => x >= -PAD && y >= -PAD && x < GW - PAD && y < GH - PAD && (l.roads[at(x, y)] & DIRS[d][2]) !== 0;
/** Goes along the road from tile to tile, keeping to one side, and turns at random. */
export class Walker {
  tx = 0; ty = 0; from = 0; to = 0; t = 0; x = 0; z = 0; dx = 1; dz = 0; v = 0; wait = 0; private n = 0; /** Moved over to pass something parked. */ shift = 0; /** Road distance to where it must go, when it has somewhere to be. */ goal: Int32Array | null = null; get there() { return !!this.goal && this.goal[at(this.tx, this.ty)] <= 0; }
  constructor(public pace: number, public lane: number, private seed: number, public size: number) {}
  start(l: Layout, x: number, y: number) { this.tx = x; this.ty = y; const d = [0, 1, 2, 3].filter(d => open(l, x, y, d)); this.to = d[Math.floor(rnd(x, y, this.seed) * d.length)] ?? 0; this.from = d.includes((this.to + 2) % 4) ? this.to : (d.find(q => q !== this.to) ?? this.to) + 2 & 3; this.t = 0; this.pose(); }
  private next(l: Layout) {
    const nx = this.tx + DIRS[this.to][0], ny = this.ty + DIRS[this.to][1], back = (this.to + 2) % 4, d = [0, 1, 2, 3].filter(d => d !== back && open(l, nx, ny, d)); if (nx < -PAD || ny < -PAD || nx >= GW - PAD || ny >= GH - PAD || !l.roads[at(nx, ny)]) { this.from = this.to; this.to = back; return; }
    this.tx = nx; this.ty = ny; this.from = this.to; this.to = d.length ? d[Math.floor(rnd(nx, ny, this.seed + this.n++) * d.length)] : back; const g = this.goal; if (g) { let best = 1e9; for (const q of [0, 1, 2, 3]) if (open(l, nx, ny, q)) { const k = g[at(nx + DIRS[q][0], ny + DIRS[q][1])] + (q === back ? 0.5 : 0); if (k < best) { best = k; this.to = q; } } }
  }
  private pose() {
    const a = DIRS[this.from], b = DIRS[this.to], cx = (this.tx + 0.5) * TILE, cz = (this.ty + 0.5) * TILE, L = this.lane + this.shift, p0 = [cx - a[0] * 4 - a[1] * L, cz - a[1] * 4 + a[0] * L], p2 = [cx + b[0] * 4 - b[1] * L, cz + b[1] * 4 + b[0] * L], turn = (this.from + 2) % 4 === this.to, p1 = this.from === this.to ? [(p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2] : turn ? [cx + a[0] * 3, cz + a[1] * 3] : [cx - (a[1] + b[1]) * L, cz + (a[0] + b[0]) * L], t = this.t, u = 1 - t;
    this.x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]; this.z = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]; const dx = u * (p1[0] - p0[0]) + t * (p2[0] - p1[0]), dz = u * (p1[1] - p0[1]) + t * (p2[1] - p1[1]), n = Math.hypot(dx, dz) || 1; this.dx = dx / n; this.dz = dz / n; return n * 2;
  }
  step(l: Layout, dt: number, others: { x: number; z: number; size: number; parked?: boolean }[]) {
    let ahead = 99, over = 0; for (const o of others) { if ((o as unknown) === this) continue; const ox = o.x - this.x, oz = o.z - this.z, f = ox * this.dx + oz * this.dz, r = ox * this.dz - oz * this.dx, s = Math.abs(r); if (o.parked && f > -(this.size + o.size) / 2 - 1 && f < 16 + o.size / 2 && Math.abs(r - this.shift) < 2.6) over = -2.9 * Math.sign(this.lane); if (f > 0 && s < 1.6 + o.size * 0.2) ahead = Math.min(ahead, f - (this.size + o.size) / 2); }
    const bend = this.from === this.to ? 1 : 0.5; this.shift += (over - this.shift) * Math.min(1, dt * 1.5); if (this.there) ahead = 0; let go = this.pace * bend * Math.min(1, Math.max(0, (ahead - 1.2) / 6)); if (this.there) this.wait = 0; else if (go < 0.2) { this.wait += dt; if (this.wait > 6) go = this.pace * 0.3; if (this.wait > 9) this.wait = 0; } else if (this.wait < 6) this.wait = 0; else this.wait = Math.max(0, this.wait - dt * 2);
    this.v += (go - this.v) * Math.min(1, dt * 2); const len = this.pose(); this.t += (this.v * dt) / Math.max(2, len); if (this.t >= 1) { this.next(l); this.t = 0; } this.pose();
  }
}

/** Distance along the roads to the tile nearest a point. */
export function roadsTo(l: Layout, x: number, z: number, near = 12) {
  const o = new Int32Array(GW * GH).fill(99999); let best = 1e9, bx = 0, by = 0; for (let y = l.y0; y < l.y1; y++) for (let i = l.x0; i < l.x1; i++) if (l.roads[at(i, y)]) { const d = Math.hypot((i + 0.5) * TILE - x, (y + 0.5) * TILE - z), s = d < near ? 28 + near - d : d; if (s < best) { best = s; bx = i; by = y; } }
  const list = [[bx, by]]; o[at(bx, by)] = 0; for (let k = 0; k < list.length; k++) { const [i, j] = list[k]; for (let d = 0; d < 4; d++) if (open(l, i, j, d)) { const a = i + DIRS[d][0], b = j + DIRS[d][1]; if (a >= -PAD && b >= -PAD && a < GW - PAD && b < GH - PAD && o[at(a, b)] === 99999) { o[at(a, b)] = o[at(i, j)] + 1; list.push([a, b]); } } } return o;
}
/** A way on foot around everything solid, on a grid of one metre. Empty when there is none close by. */
export function footpath(b: Body, site: Site, ax: number, az: number, bx: number, bz: number, most = 7000): [number, number][] {
  const W = 4096, key = (i: number, j: number) => (j + 2048) * W + i + 2048, sx = Math.round(ax), sz = Math.round(az), gx = Math.round(bx), gz = Math.round(bz), from = new Map<number, number>(), cost = new Map<number, number>([[key(sx, sz), 0]]), heap: [number, number, number][] = [[0, sx, sz]], free = new Map<number, boolean>();
  const ok = (i: number, j: number) => { const k = key(i, j); let f = free.get(k); if (f === undefined) free.set(k, (f = b.open(site, i, j, 0.12))); return f; };
  for (let n = 0; heap.length && n < most; n++) {
    const [, x, z] = heap[0], last = heap.pop()!; if (heap.length) { heap[0] = last; for (let i = 0; ;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= heap[i][0]) break; [heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } }
    if (Math.abs(x - gx) <= 1 && Math.abs(z - gz) <= 1) { const o: [number, number][] = [[bx, bz]]; for (let k = key(x, z); k !== undefined && k !== key(sx, sz); k = from.get(k)!) o.push([(k % W) - 2048, Math.floor(k / W) - 2048]); o.push([ax, az]); o.reverse(); return straighten(b, site, o); }
    const g = cost.get(key(x, z))!; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { if ((!i && !j) || !ok(x + i, z + j) || (i && j && (!ok(x + i, z) || !ok(x, z + j)))) continue; const k = key(x + i, z + j), c = g + Math.hypot(i, j); if (c >= (cost.get(k) ?? 1e9)) continue; cost.set(k, c); from.set(k, key(x, z)); let q = heap.push([c + Math.hypot(x + i - gx, z + j - gz) * 1.15, x + i, z + j]) - 1; while (q) { const p = (q - 1) >> 1; if (heap[p][0] <= heap[q][0]) break; [heap[p], heap[q]] = [heap[q], heap[p]]; q = p; } }
  } return [];
}
function straighten(b: Body, site: Site, p: [number, number][]) { const o = [p[0]]; for (let i = 0; i < p.length - 1;) { let j = Math.min(p.length - 1, i + 14); for (; j > i + 1; j--) { const [ax, az] = p[i], [bx, bz] = p[j], n = Math.ceil(Math.hypot(bx - ax, bz - az) / 0.5); let ok = true; for (let k = 1; k < n && ok; k++) ok = b.open(site, ax + ((bx - ax) * k) / n, az + ((bz - az) * k) / n, 0.12); if (ok) break; } o.push(p[j]); i = j; } return o; }

/** Where someone stands to do a job, which way they face, and what their hands reach for. */
export interface Post { x: number; z: number; yaw: number; clip: Clip; at?: THREE.Vector3; /** Who this is for: a job's number, or a place to spend the day. */ id?: number }
interface Folk { w: Walker; p: Person; v: number; mode: 'walk' | 'post' | 'go' | 'work' | 'back'; post?: Post; path: [number, number][]; leg: number; x: number; z: number; yaw: number; hail: number; rest: number; role: string }
const ROLES = ['Outside operator', 'Mechanic', 'Safety officer', 'Pipefitter', 'Process engineer', 'Instrument technician', 'Inspector', 'Shift supervisor'];
const face = (from: number, to: number, k: number) => from + Math.atan2(Math.sin(to - from), Math.cos(to - from)) * Math.min(1, k);
/** Something a crew was called to, or may be. `crew` is the day they finish, or 0. */
export interface Call { id: number; crew: number; pos: THREE.Vector3; stand: Post[]; /** For a fire: how wide it is in metres, and whether the engine should be there by now. */ fire?: { r: number; here: boolean } }
/** Metres that water from a fire engine reaches, with a little to spare. */
export const RANGE = 50;
interface Lorry { w: Walker; v: Vehicle; yaw: number }

export class Traffic {
  group = new THREE.Group(); movers: Solid[] = []; mine = [new Car('pickup'), new Car('fireengine'), new Car('forklift')]; /** The one being driven, or the last one. */ car = this.mine[0]; fleet: Lorry[] = []; crew: Folk[] = []; /** Water from the crew's fire engine. */ hose: { from: THREE.Vector3; dir: THREE.Vector3 } | null = null;
  private layout?: Layout; private parked = new Set<Car>(); private own = new Map<Car, Vehicle>(); private beam = new THREE.SpotLight('#fff1d0', 0, 60, 0.55, 0.6, 1.2); private clock = 0;
  constructor() { this.group.add(this.beam, this.beam.target); }
  private roads(l: Layout) { const o: [number, number][] = []; for (let y = l.y0; y < l.y1; y++) for (let x = l.x0; x < l.x1; x++) if (l.roads[at(x, y)]) o.push([x, y]); return o; }
  lay(l: Layout, b: Body, site: Site, posts: Post[] = []) {
    this.layout = l; const r = this.roads(l), put = (w: Walker, i: number) => { const q = r[Math.floor(rnd(i, 7, 50) * r.length)]; if (q) w.start(l, q[0], q[1]); }, person = (i: number) => new Person(WORKERS[i % WORKERS.length], i * 1.7 + 0.4);
    if (!this.fleet.length && r.length && rigs.size) {
      ([['tanker', '#d9d9d4'], ['pickup', '#d9d7cf'], ['fireengine', '#a11c14'], ['tanker', '#1f4f86'], ['forklift', '#e2a012'], ['pickup', '#d9d7cf'], ['car', '#31404c'], ['tanker', '#8e2a1e']] as const).forEach(([n, c], i) => { if (!rigs.has(n)) return; const v = new Vehicle(n, c), w = new Walker(n === 'forklift' ? 3 : n === 'tanker' ? 6.5 : 8, 1.4, i * 13 + 5, SPEC[n].long); v.seat(person(i + 31)); this.group.add(v.root); put(w, i); this.fleet.push({ w, v, yaw: 0 }); });
      for (let i = 0; i < 14; i++) { const w = new Walker(1.2 + rnd(i, 3) * 0.3, i % 2 ? 3.35 : -3.35, i * 17 + 200, 0.6), p = person(i); this.group.add(p.root); put(w, 100 + i); this.crew.push({ w, p, v: 0, mode: 'walk', path: [], leg: 0, x: w.x, z: w.z, yaw: 0, hail: 0, rest: 0, role: ROLES[i % ROLES.length] }); }
      for (const [c, paint] of [[this.mine[0], '#ffb000'], [this.mine[1], '#a11c14'], [this.mine[2], '#e2a012']] as const) if (rigs.has(c.kind)) { const v = new Vehicle(c.kind, paint); this.own.set(c, v); this.group.add(v.root); }
    } else { this.fleet.forEach((f, i) => { if (!l.roads[at(f.w.tx, f.w.ty)]) put(f.w, i); f.w.goal = null; }); this.crew.forEach((c, i) => { if (!l.roads[at(c.w.tx, c.w.ty)]) put(c.w, 100 + i); }); }
    // Two in five people have a place to be. The others walk their rounds. Whoever is standing at a post that still exists stays there.
    const same = (p: Post, q?: Post) => !!q && Math.hypot(p.x - q.x, p.z - q.z) < 0.5, spare = posts.filter(p => !this.crew.some(c => c.mode === 'post' && same(p, c.post)));
    this.crew.forEach((c, i) => { if (i % 5 > 1 || c.mode === 'go' || c.mode === 'work' || (c.mode === 'post' && posts.some(p => same(p, c.post)))) return; c.post = spare.shift(); if (c.post) { c.mode = 'post'; Object.assign(c, { x: c.post.x, z: c.post.z, yaw: c.post.yaw }); } else c.mode = 'walk'; });
    for (const c of this.parked) if (!c.clear(b, site, c.x, c.z, c.yaw)) this.parked.delete(c);
  }
  /** Leave your vehicles on the road, the pickup closest. */
  park(b: Body, site: Site, x: number, z: number) { for (const c of this.mine) if (!this.parked.has(c)) this.leave(c, b, site, x, z, c.kind === 'pickup' ? 5 : 11); }
  /** Put one vehicle on the road near a point, but not closer than `near`. */
  leave(c: Car, b: Body, site: Site, x: number, z: number, near = 5) {
    if (!this.layout) return; let best = 1e9; const old = { x: c.x, z: c.z, yaw: c.yaw }; for (const [i, j] of this.roads(this.layout)) { const m = this.layout.roads[at(i, j)], ns = m === (N | S); if (!ns && m !== (E | WE)) continue; const px = (i + 0.5) * TILE + (ns ? 1.5 : 0), pz = (j + 0.5) * TILE + (ns ? 0 : 1.5), d = Math.hypot(px - x, pz - z), yaw = ns ? 0 : -Math.PI / 2; if (d < best && d > near && c.clear(b, site, px, pz, yaw) && this.mine.every(o => o === c || !this.parked.has(o) || Math.hypot(o.x - px, o.z - pz) > (o.spec.long + c.spec.long) / 2 + 2)) { best = d; Object.assign(c, { x: px, z: pz, yaw, v: 0 }); this.parked.add(c); } } if (best === 1e9) Object.assign(c, old);
  }
  /** Put a fire engine within range of a fire: on the road if one comes close, or else on open ground. `x`, `z` is where the player will be. */
  ready(c: Car, b: Body, site: Site, fire: THREE.Vector3, r: number, x: number, z: number) {
    this.leave(c, b, site, x, z, 9); if (this.parked.has(c) && Math.hypot(c.x - fire.x, c.z - fire.z) < RANGE) return; let best = 1e9; const others = this.mine.filter(o => o !== c && this.parked.has(o));
    for (let far = r + 14; far < RANGE - 3; far += 3) for (let i = 0; i < 32; i++) for (const yaw of [0, -Math.PI / 2]) { const a = i * Math.PI / 16, px = fire.x + Math.cos(a) * far, pz = fire.z + Math.sin(a) * far, d = Math.hypot(px - x, pz - z); if (d < 9 || d >= best || others.some(o => Math.hypot(o.x - px, o.z - pz) < (o.spec.long + c.spec.long) / 2 + 2) || !c.clear(b, site, px, pz, yaw)) continue; best = d; Object.assign(c, { x: px, z: pz, yaw, v: 0 }); this.parked.add(c); }
  }
  /** Nobody is driving. */
  empty() { for (const v of this.own.values()) v.seat(null); }
  /** Your vehicle close enough to get into. */
  near(x: number, z: number) { let best: Car | null = null, d = 1.7; for (const c of this.parked) { const g = c.gap(x, z); if (g < d) { d = g; best = c; } } return best; }
  /** The person you are facing within a few steps, and what they have to say. */
  facing(x: number, z: number, yaw: number) { let best: Folk | null = null, d = 4; for (const c of this.crew) { const dx = c.x - x, dz = c.z - z, e = Math.hypot(dx, dz), a = Math.atan2(-dx, -dz) - yaw; if (e < d && Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < 0.5 && c.p.root.visible) { d = e; best = c; } } return best; }
  /** Is someone from the crew at this job yet, and the points where hands are at work. */
  at(id: number) { return this.crew.filter(c => c.mode === 'work' && Math.floor((c.post?.id ?? -10) / 10) === id); }

  /** Send people to the jobs a crew was called for, and the fire engine to fires. */
  dispatch(b: Body, site: Site, jobs: Call[]) {
    for (const j of jobs) if (j.crew) j.stand.forEach((s, k) => {
      if (this.crew.some(c => (c.mode === 'go' || c.mode === 'work') && c.post?.id === j.id * 10 + k)) return; const free = this.crew.filter(c => c.mode === 'walk' || c.mode === 'post' || c.mode === 'back').sort((p, q) => Math.hypot(p.x - s.x, p.z - s.z) - Math.hypot(q.x - s.x, q.z - s.z)).slice(0, 2);
      for (const c of free) { const path = footpath(b, site, c.x, c.z, s.x, s.z); if (!path.length) continue; Object.assign(c, { mode: 'go', path, leg: 1, post: { ...s, id: j.id * 10 + k } }); return; }
    });
    const live = new Set(jobs.filter(j => j.crew).map(j => j.id)); for (const c of this.crew) if ((c.mode === 'go' || c.mode === 'work') && c.post?.id !== undefined && !live.has(Math.floor(c.post.id / 10))) { const w = c.w, path = footpath(b, site, c.x, c.z, w.x, w.z); Object.assign(c, { mode: 'back', path: path.length ? path : [[c.x, c.z], [w.x, w.z]], leg: 1, post: undefined }); }
    // Only to fires that a road comes close to. The others get an engine that is drawn beside the fire.
    const l = this.layout, near = (j: Call) => !!j.fire && !!j.crew && !!l && this.roads(l).some(([x, y]) => Math.hypot((x + 0.5) * TILE - j.pos.x, (y + 0.5) * TILE - j.pos.z) < RANGE), fire = jobs.find(j => j.id === this.target && near(j)) ?? jobs.find(near), truck = this.fleet.find(f => f.v.kind === 'fireengine'); this.target = truck && fire ? fire.id : 0; if (truck && this.layout) { const w = truck.w; if (!fire) { w.goal = null; this.sent = 0; } else if (!w.goal || this.sent !== fire.id) { w.goal = roadsTo(this.layout, fire.pos.x, fire.pos.z, fire.fire!.r + 9); this.sent = fire.id; } w.pace = fire ? 13 : 8;
      // The world decides when the engine arrives, so a truck still on its way gets there then.
      if (fire?.fire!.here && !w.there) { const r = this.roads(this.layout).find(([x, y]) => w.goal![at(x, y)] === 0); if (r) { w.start(this.layout, r[0], r[1]); w.v = 0; } } } this.blaze = fire?.pos ?? null;
  }
  private blaze: THREE.Vector3 | null = null; private sent = 0; /** The fire the crew's engine is sent to, or 0. */ target = 0;
  frame(dt: number, day: number, eye: THREE.Vector3, me: { x: number; z: number; speed: number } | null, driving: boolean, detail: number, ready: boolean, o: { fires: THREE.Vector3[]; aim: THREE.Vector3; seen: (x: number, z: number, r: number) => boolean; player: Person; steer: number; turned: number }) {
    if (!this.layout) return; this.clock += dt; const l = this.layout, wheels = this.fleet.map(f => f.w), block = [...wheels, ...[...this.parked].map(c => ({ x: c.x, z: c.z, size: c.spec.long, parked: !(driving && c === this.car) })), ...(me ? [{ x: me.x, z: me.z, size: 1.5 }] : []), ...this.crew.filter(c => c.mode === 'go' || c.mode === 'back').map(c => ({ x: c.x, z: c.z, size: 1 }))]; this.movers = []; this.hose = null;
    const people = detail > 200 ? 14 : detail > 60 ? 10 : 7, box = (x: number, z: number, dx: number, dz: number, l: number, h: number, wide = 2.4) => { const a = Math.abs(dx), b = Math.abs(dz); this.movers.push({ x, z, hw: (l * a + wide * b) / 2, hd: (l * b + wide * a) / 2, y0: 0, y1: h }); };
    const show = (v: Vehicle, d: number, x: number, z: number) => { const near = d < 14 || o.seen(x, z, v.spec.long / 2 + 1), k = near ? lodAt(d - v.spec.long / 2, detail, 5) : -1; v.rig.show(k); if (v.driver) { v.driver.rig.show(k < 0 || d > 45 ? -1 : d < 9 && k === 0 ? 1 : 2); } return k >= 0; };
    for (const f of this.fleet) {
      const old = f.w.v; if (ready) f.w.step(l, dt, block); const d = Math.hypot(f.w.x - eye.x, f.w.z - eye.z), yaw = Math.atan2(-f.w.dx, -f.w.dz), turned = Math.atan2(Math.sin(yaw - f.yaw), Math.cos(yaw - f.yaw)); f.yaw = yaw; const on = show(f.v, d, f.w.x, f.w.z), v = ready ? f.w.v : 0; if (on || f.w.goal) f.v.step(dt, f.w.x, f.w.z, yaw, v, Math.max(-1, Math.min(1, dt > 0 && v > 0.3 ? (-turned / dt / v) * 6 : 0)), Math.abs(turned) < 0.5 ? turned : 0);
      const alarm = f.w.goal ? 1 : f.v.kind === 'forklift' || f.v.kind === 'pickup' ? 0.5 : 0; f.v.signals(1, f.w.v < old - 0.02 || f.w.v < 0.2 ? 1 : 0, alarm); if (d < 60) box(f.w.x, f.w.z, f.w.dx, f.w.dz, f.w.size, 3, f.v.spec.wide + 0.2);
      if (f.w.goal && this.blaze && f.v.kind === 'fireengine') { const p = this.blaze, flat = Math.hypot(p.x - f.w.x, p.z - f.w.z); if (f.w.there && f.w.v < 1 && flat < 75) { const y = pitchTo(flat, p.y - 3.4), dir = new THREE.Vector3((p.x - f.w.x) / flat, Math.tan(y), (p.z - f.w.z) / flat).normalize(), from = f.v.aim(dir); if (from) this.hose = { from, dir }; } }
    }
    this.crew.forEach((c, i) => {
      const d = Math.hypot(c.x - eye.x, c.z - eye.z), px = c.x, pz = c.z; let clip: Clip = 'gait', look: THREE.Vector3 | null = null, aimAt: THREE.Vector3 | undefined, yaw = c.yaw, fire: THREE.Vector3 | null = null, fd = 48; for (const q of o.fires) { const e = Math.hypot(q.x - c.x, q.z - c.z); if (e < fd) { fd = e; fire = q; } }
      const free = c.mode === 'walk' || c.mode === 'post'; c.rest -= dt; c.hail -= dt; if (free && me && c.rest <= 0 && !fire && me.speed < 2 && Math.hypot(me.x - c.x, me.z - c.z) < 4.5) { c.hail = 2.6; c.rest = 45; }
      const watch = fire && fd > 17 && (this.clock * 0.13 + i * 0.37) % 1 < 0.6;
      if (c.mode === 'go' || c.mode === 'back') { const t = c.path[c.leg]; if (!t) { if (c.mode === 'go') c.mode = 'work'; else c.mode = 'walk'; } else if (ready) { const dx = t[0] - c.x, dz = t[1] - c.z, e = Math.hypot(dx, dz), pace = c.mode === 'go' ? 3.8 : 1.5, s = Math.min(e, pace * dt); if (e < 0.12 || s >= e) { c.x = t[0]; c.z = t[1]; c.leg++; } else { c.x += (dx / e) * s; c.z += (dz / e) * s; } if (e > 0.05) yaw = Math.atan2(-dx, -dz); } }
      else if (c.mode === 'work') { const s = c.post!; c.x += (s.x - c.x) * Math.min(1, dt * 5); c.z += (s.z - c.z) * Math.min(1, dt * 5); yaw = s.yaw; clip = s.clip; aimAt = s.at; look = s.at ?? null; }
      else if (c.hail > 0 && me) { clip = c.hail > 0.5 ? 'wave' : 'idle'; look = o.player.where('head'); yaw = Math.atan2(-(me.x - c.x), -(me.z - c.z)); }
      else if (watch) { clip = (this.clock * 0.13 + i * 0.37) % 1 < 0.3 ? 'point' : 'idle'; aimAt = fire!; look = fire; yaw = Math.atan2(-(fire!.x - c.x), -(fire!.z - c.z)); }
      else if (c.mode === 'post' && c.post) { yaw = c.post.yaw; clip = c.post.clip; aimAt = c.post.at; look = clip === 'talk' || clip === 'idle' ? c.post.at ?? null : null; if (clip === 'talk' && (this.clock * 0.09 + i * 0.5) % 1 < 0.5) clip = 'idle'; }
      else { const pace = c.w.pace; if (fire && fd < 17) c.w.pace = 4; if (ready) c.w.step(l, dt, [...wheels.filter(w => Math.hypot(w.x - c.w.x, w.z - c.w.z) < 4), ...(me && Math.hypot(me.x - c.w.x, me.z - c.w.z) < 3 ? [{ ...me, size: 0.4 }] : [])]); c.w.pace = pace; c.x = c.w.x; c.z = c.w.z; yaw = Math.atan2(-c.w.dx, -c.w.dz); }
      c.yaw = face(c.yaw, yaw, dt * 7); const sp = ready && dt > 0 ? Math.min(6, Math.hypot(c.x - px, c.z - pz) / dt) : 0; c.v += (sp - c.v) * Math.min(1, dt * 10); if (clip === 'idle' && c.v > 0.3) clip = 'gait';
      const lod = i < people || c.mode !== 'walk' ? (d < 5 || o.seen(c.x, c.z, 1.2) ? lodAt(d, detail, 0) : -1) : -1; c.p.rig.show(lod); c.p.root.visible = lod >= 0; if (lod < 0) return; c.p.rig.shadow(d < 45); c.p.place(c.x, 0, c.z, c.yaw); if (d < 70 || (Math.floor(this.clock * 60) + i) % 3 === 0) c.p.step(d < 70 ? dt : dt * 3, clip, { v: c.v, at: aimAt, look, done: (this.clock * 0.16) % 1 });
    });
    for (const [c, v] of this.own) {
      const on = this.parked.has(c), active = driving && c === this.car; v.root.visible = on; if (!on) continue; const d = Math.hypot(c.x - eye.x, c.z - eye.z); if (active && !v.driver) v.seat(o.player); else if (!active && v.driver) v.seat(null); show(v, active ? Math.min(d, 6) : d, c.x, c.z); if (active) v.driver!.rig.show(0); v.step(dt, c.x, c.z, c.yaw, active ? c.v : 0, active ? o.steer : 0, active ? o.turned : 0); v.lift(c.height); v.signals(active ? 1 : 0, active && c.brake ? 1 : 0, active && c.kind !== 'forklift' ? (c.water || o.fires.length ? 1 : 0) : active ? 0.6 : 0);
      if (c.kind === 'fireengine') { const from = v.aim(active ? o.aim : new THREE.Vector3(-Math.sin(c.yaw), 0.05, -Math.cos(c.yaw))); if (active && c.water && from) this.stream = { from, dir: o.aim.clone() }; else if (this.stream) this.stream = null; } const s = Math.sin(c.yaw), k = Math.cos(c.yaw); if (active) { const f = c.spec.long / 2; this.beam.position.set(c.x - s * f, 1, c.z - k * f); this.beam.target.position.set(c.x - s * (f + 22), 0, c.z - k * (f + 22)); } else box(c.x, c.z, -s, -k, c.spec.long, c.kind === 'pickup' ? 1.7 : 2.4, c.spec.wide);
    } this.beam.intensity = driving ? (1 - day) * 900 : 0;
  }
  /** Water from the fire engine you drive. */
  stream: { from: THREE.Vector3; dir: THREE.Vector3 } | null = null;
}
export const G = 4.9, SPEED = 34.5, DRAG = 0.09;
/** Where the water is after a while: the same curve the spray is drawn with. */
export const along = (from: THREE.Vector3, dir: THREE.Vector3, t: number, power = 1, out = new THREE.Vector3()) => { const s = SPEED * power * t * (1 - DRAG * t); return out.set(from.x + dir.x * s, from.y + dir.y * s - G * t * t, from.z + dir.z * s); };
/** How close the water comes to a point. */
export function splash(from: THREE.Vector3, dir: THREE.Vector3, p: THREE.Vector3, power = 1) { let best = 1e9; const q = new THREE.Vector3(); for (let t = 0.05; t < 3.6; t += 0.04) { along(from, dir, t, power, q); if (q.y < -0.3) break; best = Math.min(best, q.distanceTo(p)); } return best; }
/** Angle that carries the water `flat` metres out and `up` metres above the nozzle. */
export function pitchTo(flat: number, up: number) { let best = 0.3, d = 1e9; for (let a = -0.3; a < 1; a += 0.02) for (let t = 0.05; t < 3; t += 0.05) { const s = SPEED * t * (1 - DRAG * t), e = Math.hypot(Math.cos(a) * s - flat, Math.sin(a) * s - G * t * t - up); if (e < d) { d = e; best = a; } } return best; }
