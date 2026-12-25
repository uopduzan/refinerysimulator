/** Walking, climbing, and collision. No graphics, so it can be tested on its own. */
import { Deck, Ladder, Solid } from './kit';
export interface Site { solids: Solid[]; decks: Deck[]; ladders: Ladder[]; w: number; d: number }
export interface Input { fwd: number; side: number; run: boolean; jump: boolean }
export const TALL = 1.8, WIDE = 0.35, STEP = 0.45;

export class Body {
  x = 0; y = 0; z = 0; vy = 0; yaw = 0; pitch = 0; onGround = true; climbing: Ladder | null = null; stride = 0; speed = 0; private rest = 0;
  move(site: Site, inp: Input, dt: number) {
    const sin = Math.sin(this.yaw), cos = Math.cos(this.yaw), len = Math.hypot(inp.fwd, inp.side) || 1, f = inp.fwd / len, s = inp.side / len; this.rest -= dt;
    // Forward is -z at yaw 0.
    let dx = -sin * f + cos * s, dz = -cos * f - sin * s;
    const near = site.ladders.find(l => Math.hypot(l.x - this.x, l.z - this.z) < 0.9 && this.y > l.y0 - 1 && this.y < l.y1 + 0.3);
    if (!this.climbing && near && this.rest <= 0 && this.y < near.y1 - 0.3 && dx * near.nx + dz * near.nz > 0.5) this.climbing = near;
    if (this.climbing) {
      const l = this.climbing, up = this.pitch < -0.7 ? -inp.fwd : inp.fwd; this.x = l.x; this.z = l.z; this.vy = 0; this.speed = Math.abs(up) * 3; this.stride += up * dt * 5; this.y += up * dt * (inp.run ? 6 : 3.4); this.onGround = false;
      const off = (y: number) => { this.y = y; this.x = l.x + l.nx * 0.95; this.z = l.z + l.nz * 0.95; this.climbing = null; this.rest = 0.5; this.onGround = true; };
      if (this.y >= l.y1) off(l.y1); else if (this.y <= Math.max(0, l.y0)) { this.y = Math.max(0, l.y0); if (up < 0) { this.climbing = null; this.rest = 0.6; this.x -= l.nx * 0.5; this.z -= l.nz * 0.5; } }
      else if (inp.jump) { const d = site.decks.filter(d => Math.hypot(d.x - l.x, d.z - l.z) < d.r1 + 1 && Math.abs(d.y - this.y) < 2.2).sort((a, b) => Math.abs(a.y - this.y) - Math.abs(b.y - this.y))[0]; if (d) off(d.y); else { this.climbing = null; this.rest = 0.6; } }
      return;
    }
    const v = inp.fwd || inp.side ? (inp.run ? 11 : 4.6) : 0; this.speed += (v - this.speed) * Math.min(1, dt * 12); this.stride += this.speed * dt * 1.7; dx *= this.speed * dt; dz *= this.speed * dt;
    if (inp.jump && this.onGround) { this.vy = 5; this.onGround = false; }
    this.x = Math.min(site.w + 40, Math.max(-40, this.x + dx)); this.z = Math.min(site.d + 40, Math.max(-40, this.z + dz)); this.push(site);
    this.vy -= 13 * dt; const was = this.y, floor = this.floor(site, was); this.y += this.vy * dt;
    if (this.y <= floor + (this.onGround && this.vy <= 0 ? STEP : 0)) { this.y = floor; this.vy = 0; this.onGround = true; } else this.onGround = false;
  }
  /** Highest surface under the feet that can be stepped onto. */
  floor(site: Site, y: number) {
    let best = 0; const top = y + STEP;
    for (const s of site.solids) if (s.y1 <= top && s.y1 > best && (s.r ? Math.hypot(this.x - s.x, this.z - s.z) < s.r : Math.abs(this.x - s.x) < s.hw && Math.abs(this.z - s.z) < s.hd)) best = s.y1;
    for (const d of site.decks) if (d.y <= top && d.y > best) { const r = Math.hypot(this.x - d.x, this.z - d.z); if (r > d.r0 - 0.4 && r < d.r1 + 0.1) best = d.y; }
    return best;
  }
  private push(site: Site) {
    for (let k = 0; k < 2; k++) for (const s of site.solids) {
      if (s.y1 <= this.y + STEP || s.y0 >= this.y + TALL) continue; const ox = this.x - s.x, oz = this.z - s.z;
      if (s.r) { const r = s.r + WIDE, d = Math.hypot(ox, oz); if (d < r) { const q = r / (d || 1); this.x = s.x + (d ? ox * q : r); this.z = s.z + oz * q; } continue; }
      const px = s.hw + WIDE - Math.abs(ox), pz = s.hd + WIDE - Math.abs(oz); if (px <= 0 || pz <= 0) continue; if (px < pz) this.x += px * (ox < 0 ? -1 : 1); else this.z += pz * (oz < 0 ? -1 : 1);
    }
    // Handrails hold you on a deck, except at the ladder gap.
    for (const d of site.decks) if (Math.abs(this.y - d.y) < 0.6) { const ox = this.x - d.x, oz = this.z - d.z, r = Math.hypot(ox, oz), lim = d.r1 - WIDE; if (r > lim && r < d.r1 + 0.3 && this.onGround) { this.x = d.x + (ox / r) * lim; this.z = d.z + (oz / r) * lim; } }
  }
  /** Getting back onto a ladder from a deck. */
  nearLadder(site: Site) { return site.ladders.find(l => Math.hypot(l.x - this.x, l.z - this.z) < 1.5 && this.y > l.y0 - 1 && this.y < l.y1 + 0.5) ?? null; }
  grab(l: Ladder) { this.climbing = l; this.y = Math.min(this.y, l.y1 - 0.4); this.yaw = Math.atan2(-l.nx, -l.nz); }
  blocked(site: Site, x: number, y: number, z: number) { return y < 0.15 || site.solids.some(s => y > s.y0 - 0.1 && y < s.y1 + 0.1 && (s.r ? Math.hypot(x - s.x, z - s.z) < s.r + 0.15 : Math.abs(x - s.x) < s.hw + 0.15 && Math.abs(z - s.z) < s.hd + 0.15)); }
}
