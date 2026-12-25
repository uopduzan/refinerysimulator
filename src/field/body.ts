/** Walking, climbing, and collision. No graphics, so it can be tested on its own. */
import { Ladder, STEP, Shape, TALL, WIDE, bodyHits, floorIn } from './asset';
/** A simple box in the way, such as a rack post. */
export interface Solid { x: number; z: number; hw: number; hd: number; y0: number; y1: number }
/** A unit's shape, placed and turned on the site. */
export interface Placed { shape: Shape; x: number; z: number; co: number; si: number; r: number; /** Height of its base. */ y?: number; /** What it is, when it is scenery. */ name?: string }
export interface Site { solids: Solid[]; units: Placed[]; ladders: Ladder[]; w: number; d: number; /** Moving things in the way. */ movers?: Solid[]; /** Height of bare ground, 0 when missing. */ ground?: (x: number, z: number) => number; /** How far you can walk: x0, z0, x1, z1. */ limit?: [number, number, number, number] }

/** Looks up what is near a point without checking the whole site. */
const CELL = 16, grids = new WeakMap<object, { n: number; cells: Map<number, unknown[]> }>(), NONE: never[] = [], key = (x: number, z: number) => Math.floor(x / CELL) * 4096 + Math.floor(z / CELL);
function near<T>(list: T[], x: number, z: number, size: (t: T) => [number, number, number, number]): T[] {
  let g = grids.get(list); if (!g || g.n !== list.length) { g = { n: list.length, cells: new Map() }; for (const t of list) { const [cx, cz, hw, hd] = size(t); for (let i = Math.floor((cx - hw - 1) / CELL); i <= Math.floor((cx + hw + 1) / CELL); i++) for (let j = Math.floor((cz - hd - 1) / CELL); j <= Math.floor((cz + hd + 1) / CELL); j++) { const k = i * 4096 + j, c = g.cells.get(k); if (c) c.push(t); else g.cells.set(k, [t]); } } grids.set(list, g); }
  return (g.cells.get(key(x, z)) as T[]) ?? NONE;
}
const solids = (site: Site, x: number, z: number) => { const a = near(site.solids, x, z, s => [s.x, s.z, s.hw, s.hd]); return site.movers?.length ? [...a, ...site.movers] : a; };
/** Water deeper than this stops you. */
const DEEP = -1.3;
export interface Input { fwd: number; side: number; run: boolean; jump: boolean }

export class Body {
  x = 0; y = 0; z = 0; vy = 0; yaw = 0; pitch = 0; onGround = true; climbing: Ladder | null = null; stride = 0; speed = 0; private rest = 0;
  move(site: Site, inp: Input, dt: number) {
    const sin = Math.sin(this.yaw), cos = Math.cos(this.yaw), len = Math.hypot(inp.fwd, inp.side) || 1, f = inp.fwd / len, s = inp.side / len; this.rest -= dt;
    // Forward is -z at yaw 0.
    let dx = -sin * f + cos * s, dz = -cos * f - sin * s;
    if (!this.climbing && this.rest <= 0) { const l = this.nearLadder(site, 0.9); if (l && l.up && this.y < l.y1 - 0.5 && dx * l.nx + dz * l.nz > 0.6) this.climbing = l; }
    if (this.climbing) {
      const l = this.climbing, up = this.pitch < -0.7 ? -inp.fwd : inp.fwd; this.x = l.x; this.z = l.z; this.vy = 0; this.speed = Math.abs(up) * 3; this.stride += up * dt * 5; this.y += up * dt * (inp.run ? 6 : 3.4); this.onGround = false;
      const off = (q: { x: number; y: number; z: number }) => { this.x = q.x; this.y = q.y; this.z = q.z; this.climbing = null; this.rest = 0.6; this.onGround = true; };
      if (this.y >= l.y1) { if (l.up) off(l.up); else this.y = l.y1; } else if (this.y <= l.y0) { this.y = l.y0; if (up < 0) off(l.down ?? { x: l.x - l.nx * 0.4, y: l.y0, z: l.z - l.nz * 0.4 }); }
      else if (inp.jump) { this.climbing = null; this.rest = 0.8; }
      return;
    }
    const v = inp.fwd || inp.side ? (inp.run ? 11 : 4.6) : 0; this.speed += (v - this.speed) * Math.min(1, dt * 12); this.stride += this.speed * dt * 1.7; dx *= this.speed * dt; dz *= this.speed * dt;
    if (inp.jump && this.onGround) { this.vy = 4.8; this.onGround = false; }
    // Walking never takes you over a drop, for example at the gap in a handrail above a ladder. Jumping can.
    const edge = (x: number, z: number) => this.onGround && this.y > 1.5 && this.floor(site, this.y, x, z) < this.y - 0.6, free = (x: number, z: number) => !this.hits(site, x, z) && !edge(x, z) && (!site.ground || site.ground(x, z) > DEEP || this.floor(site, this.y, x, z) > DEEP); if (!free(this.x, this.z) || free(this.x + dx, this.z + dz)) { this.x += dx; this.z += dz; } else if (free(this.x + dx, this.z)) this.x += dx; else if (free(this.x, this.z + dz)) this.z += dz; else this.speed *= 0.5;
    const lim = site.limit ?? [-40, -40, site.w + 40, site.d + 40]; this.x = Math.min(lim[2], Math.max(lim[0], this.x)); this.z = Math.min(lim[3], Math.max(lim[1], this.z)); this.push(site);
    this.vy -= 13 * dt; const floor = this.floor(site, this.y); this.y += this.vy * dt;
    if (this.y <= floor + (this.onGround && this.vy <= 0 ? STEP : 0)) { this.y = floor; this.vy = 0; this.onGround = true; } else this.onGround = false;
  }
  private units(site: Site, x: number, z: number) { return near(site.units, x, z, u => [u.x, u.z, u.r, u.r]).filter(u => Math.abs(x - u.x) < u.r && Math.abs(z - u.z) < u.r).map(u => { const dx = x - u.x, dz = z - u.z; return { s: u.shape, y: u.y ?? 0, u, x: dx * u.co - dz * u.si, z: dx * u.si + dz * u.co }; }); }
  // In the air you cannot step up, so handrails cannot be hopped over.
  private hits(site: Site, x: number, z: number) { const y = this.onGround ? this.y : this.y - STEP + 0.1; return this.units(site, x, z).some(u => bodyHits(u.s, u.x, u.z, y - u.y)); }
  /** Highest surface under the feet that can be stepped onto. */
  floor(site: Site, y: number, x = this.x, z = this.z) {
    const top = y + (this.onGround ? STEP : 0.1); let best = site.ground ? Math.max(site.ground(x, z), -2.9) : 0; for (const s of solids(site, x, z)) if (s.y1 <= top && s.y1 > best && Math.abs(x - s.x) < s.hw && Math.abs(z - s.z) < s.hd) best = s.y1;
    for (const u of this.units(site, x, z)) best = Math.max(best, floorIn(u.s, u.x, u.z, top - u.y) + u.y); return best;
  }
  private push(site: Site) {
    for (let k = 0; k < 2; k++) for (const s of solids(site, this.x, this.z)) {
      const ox = this.x - s.x, px = s.hw + WIDE - Math.abs(ox); if (px <= 0) continue; const oz = this.z - s.z, pz = s.hd + WIDE - Math.abs(oz); if (pz <= 0 || s.y1 <= this.y + STEP || s.y0 >= this.y + TALL) continue; if (px < pz) this.x += px * (ox < 0 ? -1 : 1); else this.z += pz * (oz < 0 ? -1 : 1);
    }
  }
  nearLadder(site: Site, reach = 1.7) { let best: Ladder | null = null, d = reach; for (const l of site.ladders) { if (this.y < l.y0 - 1 || this.y > l.y1 + 0.5) continue; const e = Math.hypot(l.x - this.x, l.z - this.z); if (e < d) { d = e; best = l; } } return best; }
  grab(l: Ladder) { this.climbing = l; this.y = Math.max(l.y0 + 0.05, Math.min(this.y, l.y1 - 0.4)); this.yaw = Math.atan2(-l.nx, -l.nz); }
  /** Would a camera here be inside a wall? Thin things such as handrails do not count. */
  blocked(site: Site, x: number, y: number, z: number) { return y < (site.ground?.(x, z) ?? 0) + 0.15 || solids(site, x, z).some(s => y > s.y0 - 0.1 && y < s.y1 + 0.1 && Math.abs(x - s.x) < s.hw + 0.15 && Math.abs(z - s.z) < s.hd + 0.15) || this.units(site, x, z).some(u => [-0.8, -0.4, 0, 0.4, 0.8].every(o => u.s.hit(u.x, u.z, y - u.y + o - 0.05, y - u.y + o + 0.05))); }
  /** Can someone, or a corner of a vehicle, be here on the ground? */
  open(site: Site, x: number, z: number, wide = 0) {
    if (site.ground && site.ground(x, z) < DEEP && this.floor(site, 0.3, x, z) < DEEP) return false;
    return !near(site.solids, x, z, s => [s.x, s.z, s.hw, s.hd]).some(s => s.y0 < 1.5 && s.y1 > STEP && Math.abs(x - s.x) < s.hw + WIDE + wide && Math.abs(z - s.z) < s.hd + WIDE + wide) && !this.units(site, x, z).some(u => bodyHits(u.s, u.x, u.z, -u.y));
  }
  /** Move to the nearest open spot, so nobody starts inside a wall. */
  settle(site: Site) { const x = this.x, z = this.z; for (let r = 0; r < 30; r += 0.8) for (let i = 0; i < (r ? 16 : 1); i++) { const px = x + Math.cos(i * Math.PI / 8) * r, pz = z + Math.sin(i * Math.PI / 8) * r; if (this.open(site, px, pz, 0.4)) { this.x = px; this.z = pz; this.y = this.floor(site, 0.3, px, pz); return; } } }
  /** Name of the scenery you are looking at. */
  seen(site: Site, x: number, y: number, z: number, dx: number, dy: number, dz: number, far = 45) { for (let t = 1; t < far; t += 0.6) { const px = x + dx * t, py = y + dy * t, pz = z + dz * t; for (const u of this.units(site, px, pz)) if (u.s.hit(u.x, u.z, py - u.y - 0.15, py - u.y + 0.15)) return u.u.name ?? null; } return null; }
}
