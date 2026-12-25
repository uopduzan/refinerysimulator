/**
 * Plans everything on the site that the player did not build: roads, yards, support buildings, the fence, and trees.
 * It is worked out from the world, so the plant fills in by itself and makes room when something new is built.
 * No graphics, so it can be tested on its own. Tiles outside the building area have negative or large numbers.
 */
import { unit } from '../sim/units';
import { HT, W, World } from '../sim/world';
import { TILE } from './asset';
import { EQUIPMENT } from './equipment';

export const PAD = 40, GW = W + 2 * PAD, GH = HT + 2 * PAD;
export const N = 1, E = 2, S = 4, WE = 8;
const DIR = [[0, -1, N, S], [1, 0, E, WE], [0, 1, S, N], [-1, 0, WE, E]] as const;
/** What the ground is made of. */
export const GRASS = 0, GRAVEL = 1, SLAB = 2, PARKING = 3;
export const at = (x: number, y: number) => (y + PAD) * GW + x + PAD, inside = (x: number, y: number) => x >= -PAD && y >= -PAD && x < W + PAD && y < HT + PAD;
/** Where the public road, the railway, the shore, and the power line run. Metres for `SHORE`, tiles for the others. */
export const HIGHWAY = -27, RAIL = -15, PYLONS = -23, SHORE = HT * TILE + 96, JETTY = 52;

export interface Item { name: string; x: number; z: number; /** Turn to the left, in radians. */ turn: number; scale?: number }
export interface Layout { roads: Uint8Array; ground: Uint8Array; items: Item[]; /** Fence lines in tiles. */ x0: number; y0: number; x1: number; y1: number; gate: { x: number; z: number } | null }
/** Footprint in tiles, facing the road on its south side when `front`. */
interface Plot { name: string; w: number; h: number; front?: boolean; ground?: number; near?: string; /** Unit types it serves. */ serves?: string[]; most?: number }
const P = (name: string, w: number, h: number, front = false, near?: string, ground = GRAVEL): Plot => ({ name, w, h, front, near, ground });
const FIRST = [P('control', 3, 2, true, undefined, SLAB), P('substation', 2, 2, true), P('cooling', 5, 2, true), P('parking', 3, 2, true, 'control', PARKING), P('bigtank', 5, 5, false, 'bigtank'), P('office', 3, 2, true, 'control', SLAB), P('firehouse', 3, 2, true, undefined, SLAB), P('warehouse', 4, 3, true, undefined, SLAB), P('sphere', 3, 3, false, 'sphere'), P('workshop', 3, 2, true, 'warehouse', SLAB), P('firewater', 2, 2, true, 'firehouse'), P('bigtank', 5, 5, false, 'bigtank'), P('sphere', 3, 3, false, 'sphere'), P('clarifier', 2, 2), P('clarifier', 2, 2, false, 'clarifier'), P('bullets', 3, 2, false, 'sphere')];
const REST = [P('bigtank', 5, 5, false, 'bigtank'), P('bigtank', 5, 5, false, 'bigtank'), P('midtank', 3, 3, false, 'midtank'), P('daytanks', 3, 2), P('laydown', 2, 2, true, 'warehouse'), P('midtank', 3, 3, false, 'midtank'), P('substation', 2, 2, true), P('midtank', 3, 3, false, 'midtank'), P('trailers', 2, 1, true, 'trailers'), P('cooling', 5, 2, true), P('daytanks', 3, 2), P('laydown', 2, 2, true), P('bullets', 3, 2), P('sphere', 3, 3, false, 'sphere'), P('clarifier', 2, 2, false, 'clarifier'), P('warehouse', 4, 3, true, 'warehouse', SLAB), P('parking', 3, 2, true, 'office', PARKING), P('workshop', 3, 2, true, 'warehouse', SLAB)];
/** Working equipment, by how much it matters: first those a plant cannot run without, then the rest. */
const GEAR: (Plot & { rank: number })[] = EQUIPMENT.map(e => ({ name: e.id, w: e.w, h: e.h, front: false, ground: SLAB, serves: e.near as string[], most: e.most, rank: e.rank }));
const MOST: Record<string, number> = { bigtank: 54, midtank: 46, daytanks: 22, laydown: 10, substation: 6, trailers: 8, cooling: 5, bullets: 5, sphere: 6, warehouse: 3, clarifier: 6, parking: 3, workshop: 2 };
const TINY = ['skid', 'chemicals', 'analyzer'];
const LITTER = ['drums', 'dumpster', 'bottles', 'toilet', 'scaffold', 'hosebox', 'warning', 'shower', 'forklift', 'barrier'];
/** A repeatable random number from two whole numbers. */
export const rnd = (x: number, y: number, k = 0) => { let h = Math.imul(x + 1013, 374761393) ^ Math.imul(y + 2029, 668265263) ^ Math.imul(k + 77, 2147483647); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

export function plan(w: World, old?: Layout): Layout {
  const roads = new Uint8Array(GW * GH), ground = new Uint8Array(GW * GH), items: Item[] = [], done: Layout = { roads, ground, items, x0: 0, y0: 0, x1: 0, y1: 0, gate: null };
  // The public road and the jetty road exist before anything is built.
  const join = (x: number, y: number, d: number) => { const [dx, dy, a, b] = DIR[d]; if (inside(x, y)) roads[at(x, y)] |= a; if (inside(x + dx, y + dy)) roads[at(x + dx, y + dy)] |= b; };
  for (let y = -PAD; y < HT + PAD; y++) if (y < HT + 11) join(HIGHWAY, y, 2); roads[at(HIGHWAY, -PAD)] |= N;
  if (!w.machines.length) { trees(done); return done; }

  // What stands where. A road may cross a straight stretch of pipe rack at a right angle, never run along it.
  const FREE = 0, UNIT = 1, PIPE_X = 2, PIPE_Y = 3, BUSY = 4, occ = new Uint8Array(GW * GH); let ax = 1e9, ay = 1e9, bx = -1e9, by = -1e9;
  const grow = (x: number, y: number) => { ax = Math.min(ax, x); ay = Math.min(ay, y); bx = Math.max(bx, x + 1); by = Math.max(by, y + 1); };
  for (const m of w.machines) { const s = w.size(unit(m.type), m.rot); for (let j = 0; j < s.h; j++) for (let i = 0; i < s.w; i++) { occ[at(m.x + i, m.y + j)] = UNIT; grow(m.x + i, m.y + j); } }
  for (const l of w.links) l.path.forEach((p, i) => { const a = l.path[i - 1], b = l.path[i + 1], k = at(p.x, p.y), kind = !a || !b ? BUSY : a.y === b.y ? PIPE_X : a.x === b.x ? PIPE_Y : BUSY; occ[k] = occ[k] === FREE || occ[k] === kind ? kind : BUSY; grow(p.x, p.y); });
  // The fence moves out in steps of eight tiles, so the plant does not reshuffle with every new unit.
  const x0 = Math.max(0, Math.floor((ax - 3) / 8) * 8), y0 = Math.max(0, Math.floor((ay - 3) / 8) * 8), x1 = Math.min(W, Math.ceil((bx + 3) / 8) * 8), y1 = Math.min(HT, Math.ceil((by + 3) / 8) * 8);
  Object.assign(done, { x0: x0 - 2, y0: y0 - 2, x1: x1 + 2, y1: y1 + 2 }); for (let y = y0 - 2; y < y1 + 2; y++) for (let x = x0 - 2; x < x1 + 2; x++) ground[at(x, y)] = GRAVEL;
  for (let x = x0 - 1; x < x1; x++) { join(x, y0 - 1, 1); join(x, y1, 1); } for (let y = y0 - 1; y < y1; y++) { join(x0 - 1, y, 2); join(x1, y, 2); }
  const gy = Math.round((y0 + y1) / 2); for (let x = HIGHWAY; x < x0 - 1; x++) join(x, gy, 1); done.gate = { x: (x0 - 2) * TILE, z: (gy + 0.5) * TILE };
  const shore = Math.floor(SHORE / TILE) - 1, jx = Math.min(JETTY, x1 - 2); for (let y = y1; y < HT + 4; y++) join(jx, y, 2); for (let x = Math.min(jx, JETTY); x < Math.max(jx, JETTY); x++) join(x, HT + 4, 1); for (let y = HT + 4; y < shore; y++) join(JETTY, y, 2);

  // Avenues right across the plant, then a road from every unit to the nearest one. Straight runs are preferred.
  const cost = new Float32Array(GW * GH * 4), from = new Int32Array(GW * GH * 4);
  const route = (starts: [number, number, number, number][], goal: (t: number) => boolean, loose = false) => {
    const heap: [number, number][] = []; cost.fill(1e9); from.fill(-1); let end = -1;
    const push = (c: number, k: number, f: number) => { if (c >= cost[k]) return; cost[k] = c; from[k] = f; let i = heap.push([c, k]) - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
    const pop = () => { const top = heap[0], last = heap.pop()!; if (heap.length) { heap[0] = last; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= heap[i][0]) break; [heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } } return top; };
    for (const [x, y, d, c] of starts) push(c, at(x, y) * 4 + d, -1);
    while (heap.length) {
      const [c, k] = pop(); if (c > cost[k]) continue; const t = k >> 2, d = k & 3; if (from[k] >= 0 && goal(t)) { end = k; break; } const x = (t % GW) - PAD, y = Math.floor(t / GW) - PAD;
      for (let e = 0; e < 4; e++) { if (e !== d && (occ[t] !== FREE || e === (d + 2) % 4)) continue; const nx = x + DIR[e][0], ny = y + DIR[e][1]; if (nx < x0 - 1 || ny < y0 - 1 || nx > x1 || ny > y1) continue; const n = at(nx, ny), o = occ[n]; if (o === UNIT || o === BUSY || (o === PIPE_X && e % 2 === 1) || (o === PIPE_Y && e % 2 === 0)) continue; const by = (q: number) => [1, 3].some(z => { const v = DIR[(e + z) % 4]; return roads[at(nx + v[0] * q, ny + v[1] * q)] > 0; }), twin = roads[n] ? 0 : by(1) ? 9 : by(2) || by(3) ? 3 : 0; if (twin === 9 && !loose) continue; push(c + (o === FREE ? (roads[n] ? 0.45 : 1) : 1.3) + twin + (e !== d ? 3 : 0), n * 4 + e, k); }
    }
    for (let k = end; k >= 0 && from[k] >= 0; k = from[k]) { const t = from[k] >> 2; join((t % GW) - PAD, Math.floor(t / GW) - PAD, k & 3); } return end >= 0;
  };
  for (let n = Math.round((y1 - y0) / 18), i = 1; i <= n; i++) { const y = Math.round(y0 + ((y1 - y0) * i) / (n + 1)); route([[x0 - 1, y, 1, 0]], t => t % GW === x1 + PAD); }
  for (let n = Math.round((x1 - x0) / 18), i = 1; i <= n; i++) { const x = Math.round(x0 + ((x1 - x0) * i) / (n + 1)); route([[x, y0 - 1, 2, 0]], t => Math.floor(t / GW) === y1 + PAD); }
  for (const m of [...w.machines].sort((a, b) => a.id - b.id)) {
    const s = w.size(unit(m.type), m.rot), starts: [number, number, number, number][] = []; let touching = false;
    for (let j = -1; j <= s.h; j++) for (let i = -1; i <= s.w; i++) { if ((i < 0 || i === s.w) === (j < 0 || j === s.h)) continue; const k = at(m.x + i, m.y + j); if (roads[k]) touching = true; if (occ[k] === FREE) for (let d = 0; d < 4; d++) starts.push([m.x + i, m.y + j, d, j === s.h ? 0 : 1.5]); }
    if (!touching) route(starts, t => roads[t] > 0, true);
  }

  // Yards. Anything that still fits from last time stays where it was.
  const free = (x: number, y: number) => x >= x0 && y >= y0 && x < x1 && y < y1 && !occ[at(x, y)] && !roads[at(x, y)] && !taken[at(x, y)], taken = new Uint8Array(GW * GH), spots: { p: Plot; x: number; y: number; w: number; h: number }[] = [];
  const touches = (x: number, y: number, pw: number, ph: number) => { let best = -1, most = 0; [[x, y + ph, 1, 0, pw], [x - 1, y, 0, 1, ph], [x, y - 1, 1, 0, pw], [x + pw, y, 0, 1, ph]].forEach(([sx, sy, dx, dy, n], side) => { let c = 0; for (let i = 0; i < n; i++) if (roads[at(sx + dx * i, sy + dy * i)]) c++; if (c / n > most) { most = c / n; best = side; } }); return { side: best, share: most }; };
  const put = (p: Plot, x: number, y: number, side: number) => {
    const flip = side % 2 === 1, pw = flip ? p.h : p.w, ph = flip ? p.w : p.h; for (let j = 0; j < ph; j++) for (let i = 0; i < pw; i++) { taken[at(x + i, y + j)] = 1; ground[at(x + i, y + j)] = p.ground ?? GRAVEL; } spots.push({ p, x, y, w: pw, h: ph });
    const cx = (x + pw / 2) * TILE, cz = (y + ph / 2) * TILE, turn = -side * Math.PI / 2; if (p.name !== 'parking') { items.push({ name: p.name, x: cx, z: cz, turn }); return; }
    const co = Math.cos(turn), si = Math.sin(turn); for (let r = 0; r < 2; r++) for (let i = 0; i < 7; i++) if (rnd(x + i, y + r, 5) < 0.72) { const u = (i - 3) * 3.1, v = r ? 4 : -4; items.push({ name: ['car', 'pickup', 'car', 'car'][Math.floor(rnd(x + i, y + r, 6) * 4)], x: cx + u * co + v * si, z: cz - u * si + v * co, turn: turn + Math.PI / 2 + (rnd(x + i, y + r, 7) < 0.5 ? Math.PI : 0) }); }
  };
  const serve = (p: Plot) => w.machines.filter(m => p.serves?.includes(m.type)).map(m => { const s = w.size(unit(m.type), m.rot); return { x: m.x + s.w / 2, y: m.y + s.h / 2, r: (s.w + s.h) / 4 }; }), place = (p: Plot, fresh = false) => {
    const users = serve(p); if (p.serves?.length && !users.length) return false;
    let best: { x: number; y: number; side: number } | null = null, top = -1e9; const kin = spots.filter(s => s.p.name === (p.near ?? '')), same = p.near === p.name ? [] : spots.filter(s => s.p.name === p.name);
    for (const flip of p.w === p.h ? [0] : [0, 1]) { const pw = flip ? p.h : p.w, ph = flip ? p.w : p.h; for (let y = y0; y <= y1 - ph; y++) for (let x = x0; x <= x1 - pw; x++) {
      let ok = true; for (let j = 0; ok && j < ph; j++) for (let i = 0; i < pw; i++) if (!free(x + i, y + j)) { ok = false; break; } if (!ok) continue;
      let side = 0, score = rnd(x, y, p.w * 31 + p.name.length) * 2; if (p.front) { const t = touches(x, y, pw, ph); if (t.side < 0 || (p.w !== p.h && t.side % 2 !== flip)) continue; side = t.side; score += t.share * 6; } else if (flip) side = 1;
      let edge = 0; for (let i = -1; i <= pw; i++) for (const j of [-1, ph]) if (!free(x + i, y + j)) edge++; for (let j = 0; j < ph; j++) for (const i of [-1, pw]) if (!free(x + i, y + j)) edge++; score += (edge / (pw + ph)) * 2.2;
      const gap = (s: { x: number; y: number }) => Math.hypot(s.x - x, s.y - y); if (fresh && kin.length) score += Math.min(22, ...kin.map(gap)) * 0.4; else if (kin.length) score -= Math.min(...kin.map(gap)) * 0.25; if (same.length) score += Math.min(30, ...same.map(gap)) * 0.12; if (users.length) { const d = Math.min(...users.map(u => Math.hypot(x + pw / 2 - u.x, y + ph / 2 - u.y) - u.r)); if (d > 14) continue; score -= d * 1.6; } if (score > top) { top = score; best = { x, y, side }; }
    } }
    if (best) put(p, best.x, best.y, best.side); return !!best;
  };
  const size = (x1 - x0) * (y1 - y0), all = [...FIRST, ...REST, ...GEAR], known = new Map(all.map(p => [p.name, p])), goal = size * 0.7; let used = 0, first = FIRST.slice(0, Math.max(2, Math.round(size / 150)));
  if (old) for (const it of old.items) { const p = known.get(it.name); if (!p) continue; const side = (Math.round(-it.turn / (Math.PI / 2)) + 4) % 4, flip = side % 2 === 1, pw = flip ? p.h : p.w, ph = flip ? p.w : p.h, x = Math.round(it.x / TILE - pw / 2), y = Math.round(it.z / TILE - ph / 2); let ok = true; for (let j = 0; j < ph; j++) for (let i = 0; i < pw; i++) if (!free(x + i, y + j)) ok = false; if (ok) { put(p, x, y, side); used += pw * ph; const n = first.findIndex(q => q.name === p.name); if (n >= 0) first = first.filter((_, i) => i !== n); } }
  for (const m of w.machines) for (const l of w.links) if (l.a === m.id || l.b === m.id) used += l.path.length / 2; for (const m of w.machines) { const s = w.size(unit(m.type), m.rot); used += s.w * s.h; }
  for (const p of first) if (place(p)) used += p.w * p.h;
  const count = (p: Plot) => spots.filter(s => s.p.name === p.name).length, wants = (p: Plot) => Math.min(p.most ?? 1, p.serves?.length ? Math.ceil(serve(p).length / 1.5) : Math.max(1, Math.round(w.machines.length / 7)));
  for (const rank of [1, 2, 3]) for (let n = 1; n < 7; n++) for (const p of GEAR) if (p.rank === rank && count(p) < n && n <= wants(p) && place(p)) used += p.w * p.h;
  for (let miss = 0, i = 0; used < goal && miss < REST.length; i++) { const p = REST[i % REST.length]; if (count(p) < MOST[p.name] && place(p, count(p) % 5 === 4)) { used += p.w * p.h; miss = 0; } else miss++; }

  // Open ground away from everything is lawn.
  for (let y = y0 - 2; y < y1 + 2; y++) for (let x = x0 - 2; x < x1 + 2; x++) { let near = false; for (let j = -2; j < 3; j++) for (let i = -2; i < 3; i++) { const k = at(x + i, y + j); if (occ[k] || taken[k]) near = true; } if (!near) ground[at(x, y)] = GRASS; }
  // Small things in what is left, and along the roads.
  const tile = (x: number, y: number, u: number, v: number, name: string, turn = 0, scale = 1) => items.push({ name, x: (x + 0.5) * TILE + u, z: (y + 0.5) * TILE + v, turn, scale }), beside = (x: number, y: number) => DIR.findIndex(([dx, dy]) => occ[at(x + dx, y + dy)] === UNIT);
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    if (!free(x, y)) continue; const r = rnd(x, y, 1), near = beside(x, y); if (near >= 0) { if (r < 0.3) { tile(x, y, DIR[near][0] * 2.6 + (rnd(x, y, 2) - 0.5) * 2, DIR[near][1] * 2.2, r < 0.12 ? 'monitor' : LITTER[Math.floor(rnd(x, y, 3) * 8)], near * -Math.PI / 2 + (near % 2 ? 0 : Math.PI)); } continue; }
    if (ground[at(x, y)] === GRASS) { if (r < 0.025) tile(x, y, 0, 0, r < 0.004 ? 'mast' : r < 0.012 ? 'oak' : 'shrub', r * 900, 0.7); continue; }
    if (r < 0.2) { const n = TINY[Math.floor(rnd(x, y, 2) * TINY.length)]; { ground[at(x, y)] = SLAB; tile(x, y, 0, 0, n, Math.floor(rnd(x, y, 4) * 4) * Math.PI / 2); taken[at(x, y)] = 1; } }
    else if (r < 0.32) tile(x, y, (rnd(x, y, 3) - 0.5) * 3, (rnd(x, y, 4) - 0.5) * 3, LITTER[Math.floor(rnd(x, y, 5) * LITTER.length)], rnd(x, y, 6) * 6.3); else if (r < 0.33) { tile(x, y, 0, 0, 'mast'); taken[at(x, y)] = 1; }
  }
  { const c = spots.find(s => s.p.name === 'laydown'); if (c) { let b: [number, number] | null = null, d = 1e9; for (let y = y0; y < y1; y++) for (let x = x0; x < x1 - 1; x++) if (free(x, y) && free(x + 1, y) && Math.hypot(x - c.x, y - c.y) < d) { d = Math.hypot(x - c.x, y - c.y); b = [x, y]; } if (b) { for (let i = items.length - 1; i >= 0; i--) if (Math.floor(items[i].z / TILE) === b[1] && (Math.floor(items[i].x / TILE) - b[0]) >> 1 === 0) items.splice(i, 1); items.push({ name: 'crane', x: (b[0] + 1) * TILE, z: (b[1] + 0.5) * TILE, turn: 0 }); } } }
  for (let y = y0 - 1; y <= y1; y++) for (let x = x0 - 1; x <= x1; x++) {
    const k = at(x, y), m = roads[k]; if (!m || occ[k]) continue; const ns = m === (N | S), ew = m === (E | WE); if (!ns && !ew) continue; const n = (ns ? y : x) + (ns ? x : y) * 3, side = rnd(x, y, 8) < 0.5 ? -1 : 1, out = side * 3.55, u = ns ? out : 0, v = ns ? 0 : out, turn = ns ? (side < 0 ? Math.PI / 2 : -Math.PI / 2) : side < 0 ? Math.PI : 0;
    if (n % 5 === 0) tile(x, y, u, v, 'streetlight', turn + Math.PI); else if (n % 11 === 3) tile(x, y, u, v, 'hydrant', turn + Math.PI); else if (n % 17 === 6) tile(x, y, u, v, 'speedlimit', ns ? 0 : Math.PI / 2); else if (n % 23 === 9) tile(x, y, u, v, 'hosebox', turn + Math.PI); else if (rnd(x, y, 9) < 0.025) for (let i = 0; i < 4; i++) tile(x, y, ns ? side * 2.4 : i * 1.6 - 2.4, ns ? i * 1.6 - 2.4 : side * 2.4, 'cone');
  }
  // The fence, with a gate where the entrance and jetty roads pass.
  const fence = (x: number, z: number, turn: number, tx: number, ty: number) => { if (!roads[at(tx, ty)]) items.push({ name: 'fence', x, z, turn }); };
  for (let x = x0 - 2; x < x1 + 2; x++) { fence((x + 0.5) * TILE, (y0 - 2) * TILE, Math.PI, x, y0 - 2); fence((x + 0.5) * TILE, (y1 + 2) * TILE, 0, x, y1 + 1); } for (let y = y0 - 2; y < y1 + 2; y++) { fence((x0 - 2) * TILE, (y + 0.5) * TILE, -Math.PI / 2, x0 - 2, y); fence((x1 + 2) * TILE, (y + 0.5) * TILE, Math.PI / 2, x1 + 1, y); }
  items.push({ name: 'gatehouse', x: (x0 - 3.2) * TILE, z: gy * TILE - 1.2, turn: 0 }); trees(done); return done;
}

/** Trees and bushes outside the fence, thicker in patches. They give way to the plant as it grows. */
function trees(l: Layout) {
  const patch = (x: number, y: number) => { const s = 11, i = Math.floor(x / s), j = Math.floor(y / s), f = x / s - i, g = y / s - j, q = (a: number, b: number) => rnd(i + a, j + b, 40); return (q(0, 0) * (1 - f) + q(1, 0) * f) * (1 - g) + (q(0, 1) * (1 - f) + q(1, 1) * f) * g; };
  const south = Math.floor(SHORE / TILE) - 2, scale = (x: number, y: number) => 0.75 + rnd(x, y, 24) * 0.5;
  for (let y = -PAD - 34; y < south; y += 2) for (let x = -PAD - 40; x < W + PAD + 40; x += 2) {
    if (x >= l.x0 - 1 && x <= l.x1 && y >= l.y0 - 1 && y <= l.y1) continue; if (Math.abs(x - HIGHWAY) < 3 || Math.abs(y - RAIL) < 3 || Math.abs(y - PYLONS) < 3) continue; let clear = true; for (let j = -1; j < 3; j++) for (let i = -1; i < 3; i++) if (inside(x + i, y + j) && l.roads[at(x + i, y + j)]) clear = false; if (!clear) continue;
    const d = patch(x, y), r = rnd(x, y, 20), px = (x + rnd(x, y, 21) * 2) * TILE, pz = (y + rnd(x, y, 22) * 2) * TILE, turn = rnd(x, y, 23) * 6.3;
    if (r < (d - 0.42) * 1.15) l.items.push({ name: ['oak', 'pine', 'oak2', 'pine'][Math.floor(rnd(x, y, 25) * 4)], x: px, z: pz, turn, scale: scale(x, y) }); else if (r > 0.93 - d * 0.16) l.items.push({ name: r > 0.985 ? 'rock' : 'shrub', x: px, z: pz, turn, scale: scale(x, y) * 1.2 });
  }
}
