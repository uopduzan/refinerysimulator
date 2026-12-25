/** Walking, climbing, and collision. No graphics, so it can be tested on its own. */
import { Ladder, STEP, Shape, TALL, WIDE, bodyHits, floorIn } from './asset';
/** A simple box in the way, such as a rack post. */
export interface Solid { x: number; z: number; hw: number; hd: number; y0: number; y1: number }
/** A unit's shape, placed and turned on the site. */
export interface Placed { shape: Shape; x: number; z: number; co: number; si: number; r: number }
export interface Site { solids: Solid[]; units: Placed[]; ladders: Ladder[]; w: number; d: number }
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
    const edge = (x: number, z: number) => this.onGround && this.y > 1.5 && this.floor(site, this.y, x, z) < this.y - 0.6, free = (x: number, z: number) => !this.hits(site, x, z) && !edge(x, z); if (!free(this.x, this.z) || free(this.x + dx, this.z + dz)) { this.x += dx; this.z += dz; } else if (free(this.x + dx, this.z)) this.x += dx; else if (free(this.x, this.z + dz)) this.z += dz; else this.speed *= 0.5;
    this.x = Math.min(site.w + 40, Math.max(-40, this.x)); this.z = Math.min(site.d + 40, Math.max(-40, this.z)); this.push(site);
    this.vy -= 13 * dt; const floor = this.floor(site, this.y); this.y += this.vy * dt;
    if (this.y <= floor + (this.onGround && this.vy <= 0 ? STEP : 0)) { this.y = floor; this.vy = 0; this.onGround = true; } else this.onGround = false;
  }
  private units(site: Site, x: number, z: number) { return site.units.filter(u => Math.abs(x - u.x) < u.r && Math.abs(z - u.z) < u.r).map(u => { const dx = x - u.x, dz = z - u.z; return { s: u.shape, x: dx * u.co - dz * u.si, z: dx * u.si + dz * u.co }; }); }
  // In the air you cannot step up, so handrails cannot be hopped over.
  private hits(site: Site, x: number, z: number) { const y = this.onGround ? this.y : this.y - STEP + 0.1; return this.units(site, x, z).some(u => bodyHits(u.s, u.x, u.z, y)); }
  /** Highest surface under the feet that can be stepped onto. */
  floor(site: Site, y: number, x = this.x, z = this.z) {
    const top = y + (this.onGround ? STEP : 0.1); let best = 0; for (const s of site.solids) if (s.y1 <= top && s.y1 > best && Math.abs(x - s.x) < s.hw && Math.abs(z - s.z) < s.hd) best = s.y1;
    for (const u of this.units(site, x, z)) best = Math.max(best, floorIn(u.s, u.x, u.z, top)); return best;
  }
  private push(site: Site) {
    for (let k = 0; k < 2; k++) for (const s of site.solids) {
      const ox = this.x - s.x, px = s.hw + WIDE - Math.abs(ox); if (px <= 0) continue; const oz = this.z - s.z, pz = s.hd + WIDE - Math.abs(oz); if (pz <= 0 || s.y1 <= this.y + STEP || s.y0 >= this.y + TALL) continue; if (px < pz) this.x += px * (ox < 0 ? -1 : 1); else this.z += pz * (oz < 0 ? -1 : 1);
    }
  }
  nearLadder(site: Site, reach = 1.7) { let best: Ladder | null = null, d = reach; for (const l of site.ladders) { if (this.y < l.y0 - 1 || this.y > l.y1 + 0.5) continue; const e = Math.hypot(l.x - this.x, l.z - this.z); if (e < d) { d = e; best = l; } } return best; }
  grab(l: Ladder) { this.climbing = l; this.y = Math.max(l.y0 + 0.05, Math.min(this.y, l.y1 - 0.4)); this.yaw = Math.atan2(-l.nx, -l.nz); }
  /** Would a camera here be inside a wall? Thin things such as handrails do not count. */
  blocked(site: Site, x: number, y: number, z: number) { return y < 0.15 || site.solids.some(s => y > s.y0 - 0.1 && y < s.y1 + 0.1 && Math.abs(x - s.x) < s.hw + 0.15 && Math.abs(z - s.z) < s.hd + 0.15) || this.units(site, x, z).some(u => [-0.8, -0.4, 0, 0.4, 0.8].every(o => u.s.hit(u.x, u.z, y + o - 0.05, y + o + 0.05))); }
}
