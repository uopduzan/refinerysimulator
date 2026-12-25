/** Full-size plant equipment. It runs the same recipes as the blueprint, so every blueprint unit has a field version. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { C, Core, Kit, drawUnit } from '../render/models';
import { unit } from '../sim/units';

/** Meters in one blueprint tile. */
export const TILE = 6;
/** Units sink a little, so their concrete pads stand 12 cm above the ground. */
export const SINK = 0.1;
const m = 1 / TILE;
export interface Solid { x: number; z: number; r?: number; hw: number; hd: number; y0: number; y1: number }
export interface Deck { x: number; z: number; r0: number; r1: number; y: number }
export interface Ladder { x: number; z: number; y0: number; y1: number; /** Direction from the ladder toward the vessel. */ nx: number; nz: number }
export interface FieldModel { geo: THREE.BufferGeometry; cores: Core[]; stacks: [number, number, number][]; lamps: [number, number, number][]; flare?: [number, number, number]; solids: Solid[]; decks: Deck[]; ladders: Ladder[] }

class FieldKit extends Kit {
  solids: Solid[] = []; decks: Deck[] = []; ladders: Ladder[] = [];
  private solid(x: number, z: number, hw: number, hd: number, y0: number, y1: number, r?: number) { this.solids.push({ x, z, hw, hd, y0, y1, r }); }
  /** Detail part: drawn, but the player passes through it. */
  private bit(w: number, h: number, d: number, x: number, y: number, z: number, color: string, ry = 0) { return this.put(new THREE.BoxGeometry(w, h, d), color, x, y + h / 2, z, ry); }
  private rod(r: number, len: number, x: number, y: number, z: number, color: string, axis: 'x' | 'y' | 'z' = 'y', seg = 10) { return this.put(new THREE.CylinderGeometry(r, r, len, seg), color, x, y, z, 0, axis === 'x' ? Math.PI / 2 : 0, axis === 'z' ? Math.PI / 2 : 0); }
  private hoop(r: number, x: number, y: number, z: number, color: string, t: number, seg = 40) { return this.put(new THREE.TorusGeometry(r, t, 6, seg), color, x, y, z, 0, 0, Math.PI / 2); }
  private flange(r: number, x: number, y: number, z: number, axis: 'x' | 'y' | 'z') { return this.rod(r * 1.7, 0.012, x, y, z, C.steel, axis, 14); }

  box(w: number, h: number, d: number, x: number, y: number, z: number, color: string, ry = 0) { if (!ry && Math.max(w, d) > 0.05) this.solid(x, z, w / 2, d / 2, y, y + h); return this.bit(w, h, d, x, y, z, color, ry); }
  cyl(r: number, h: number, x: number, y: number, z: number, color: string, r2 = r, seg = 32) { if (h > 0) this.solid(x, z, 0, 0, y, y + h, Math.max(r, r2)); return this.put(new THREE.CylinderGeometry(r2, r, h, Math.max(seg, 20)), color, x, y + h / 2, z); }
  ring(r: number, x: number, y: number, z: number, color: string, t = 0.035) { return this.hoop(r, x, y, z, color, Math.min(t, 0.02)); }

  ladder(x: number, z: number, y0: number, y1: number) {
    const w = 0.038, zz = z + 0.02; for (const s of [-1, 1]) this.bit(0.01, y1 - y0 + 0.18, 0.012, x + s * w, y0, zz, C.rail);
    for (let y = y0 + 0.05; y < y1; y += 0.3 * m) this.rod(0.0035, w * 2, x, y, zz, C.rail, 'x', 5);
    for (let y = y0 + 0.42; y < y1 + 0.15; y += 0.2) this.put(new THREE.TorusGeometry(0.062, 0.0045, 4, 12, Math.PI), C.rail, x, y, zz, 0, 0, Math.PI / 2);
    for (const s of [-0.055, 0, 0.055]) if (y1 - y0 > 0.6) this.bit(0.006, y1 - y0 - 0.3, 0.006, x + s, y0 + 0.42, zz + Math.sqrt(0.062 ** 2 - s * s), C.rail);
    this.ladders.push({ x, z: zz + 0.05, y0, y1, nx: 0, nz: -1 }); return this;
  }
  catwalk(x: number, z: number, y: number, r0: number, r1: number) {
    const s = new THREE.Shape().absarc(0, 0, r1, 0, Math.PI * 2, false); s.holes.push(new THREE.Path().absarc(0, 0, r0, 0, Math.PI * 2, true));
    this.put(new THREE.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: false, curveSegments: 24 }), C.dark, x, y, z, 0, 0, Math.PI / 2);
    // Handrail, with a gap on the ladder side.
    const gap = 0.07 / r1, a0 = Math.PI / 2 + gap, sweep = Math.PI * 2 - gap * 2;
    for (const hgt of [0.55, 1.1]) { const g = new THREE.TorusGeometry(r1 - 0.01, 0.0045, 5, 40, sweep); g.rotateZ(a0); this.put(g, C.rail, x, y + hgt * m, z, 0, 0, Math.PI / 2); }
    const n = Math.max(6, Math.round((r1 * sweep) / 0.26)); for (let i = 0; i <= n; i++) { const a = a0 + (sweep * i) / n; this.rod(0.0045, 1.1 * m, x + Math.cos(a) * (r1 - 0.01), y + 0.55 * m, z + Math.sin(a) * (r1 - 0.01), C.rail, 'y', 5); }
    this.decks.push({ x, z, r0, r1, y }); return this;
  }
  column(r: number, h: number, x: number, z: number, color: string, decks: number, hot = '#ff6a2b', cool = '#5fb7d6') {
    if (h < 0.5) return this;
    this.cyl(r * 1.12, 0.22, x, 0, z, C.concrete).cyl(r, h, x, 0.22, z, color, r, 44).dome(r, x, h + 0.22, z, color, 0.7);
    for (let y = 0.55; y < h; y += 0.42) this.hoop(r, x, y, z, '#8f8d86', 0.006);
    for (let i = 0; i < 6; i++) { const a = i * 1.047; this.bit(0.03, 0.2, 0.03, x + Math.cos(a) * r * 1.03, 0.2, z + Math.sin(a) * r * 1.03, C.dark, -a); }
    const rp = r + 0.2; let top = 0;
    for (let i = 1; i <= decks; i++) {
      const y = 0.25 + (h * i) / (decks + 0.35); top = y; this.catwalk(x, z, y, r, rp); this.lamps.push([x + rp, y + 0.33, z - 0.1]); this.rod(0.005, 0.33, x + rp - 0.01, y + 0.16, z - 0.1, C.dark);
      for (let k = 0; k < 8; k++) { const a = k * 0.785 + 0.39; this.bit(0.19, 0.03, 0.012, x + Math.cos(a) * (r + 0.09), y - 0.03, z + Math.sin(a) * (r + 0.09), C.dark, -a); }
      // Manway and side nozzle at each deck.
      this.rod(0.05, 0.09, x - r - 0.02, y + 0.17, z, C.steel, 'x', 18); this.rod(0.066, 0.015, x - r - 0.07, y + 0.17, z, C.dark, 'x', 18);
    }
    if (decks) this.ladder(x, z + rp, 0.12, top);
    // Overhead line comes off the top and runs down the back.
    this.rod(0.05, 0.14, x, h + 0.22 + r * 0.7, z, C.steel); this.put(new THREE.SphereGeometry(0.052, 12, 8), C.steel, x, h + 0.29 + r * 0.7, z); this.rod(0.05, r + 0.1, x, h + 0.29 + r * 0.7, z - (r + 0.1) / 2, C.steel, 'z');
    this.put(new THREE.SphereGeometry(0.052, 12, 8), C.steel, x, h + 0.29 + r * 0.7, z - r - 0.1); const drop = h + r * 0.7 - 0.2; this.rod(0.05, drop, x, 0.49 + drop / 2, z - r - 0.1, C.steel, 'y', 12);
    this.cores.push({ r: r * 0.86, h: h * 0.95, x, y: 0.25 + h * 0.48, z, hot, cool }); return this;
  }
  furnace(w: number, d: number, h: number, x: number, z: number, stack = 3.2) {
    const leg = 0.4; this.solid(x, z, w / 2, d / 2, leg, h + 0.12); this.bit(w, h - leg + 0.12, d, x, leg, z, C.brick);
    for (const sx of [-1, 0, 1]) for (const sz of [-1, 1]) { this.box(0.06, h + 0.15, 0.06, x + sx * w * 0.48, 0, z + sz * d * 0.5, C.dark); }
    const n = Math.round(w / 0.17); for (let i = 1; i < n; i++) for (const sz of [-1, 1]) this.bit(0.018, h - leg, 0.02, x - w / 2 + (w * i) / n, leg + 0.06, z + sz * (d / 2 + 0.01), '#7d4630');
    for (let k = 1; k < 4; k++) for (const sz of [-1, 1]) this.bit(w, 0.02, 0.025, x, leg + ((h - leg) * k) / 4, z + sz * (d / 2 + 0.012), C.dark);
    for (let i = 0; i < 4; i++) for (const sz of [-0.25, 0.25]) { const bx = x + (i - 1.5) * w * 0.23; this.rod(0.05, 0.12, bx, leg - 0.05, z + sz * d, C.dark, 'y', 12); this.rod(0.012, 0.3, bx, 0.24, z + sz * d, C.steel); this.bit(0.05, 0.03, 0.008, bx, leg + 0.1, z + Math.sign(sz) * (d / 2 + 0.006), '#ffb84a'); }
    this.box(w * 0.72, 0.5, d * 0.72, x, h + 0.12, z, C.dark); this.rod(0.03, w + 0.2, x, h + 0.35, z + d * 0.4, C.steel, 'x');
    this.cyl(0.2, stack, x, h + 0.6, z, C.steel, 0.16, 28); for (let y = 0.4; y < stack; y += 0.4) this.hoop(0.195 - 0.03 * (y / stack), x, h + 0.6 + y, z, y > stack - 0.7 ? C.red : '#8f8d86', 0.01, 28);
    this.stacks.push([x, h + 0.6 + stack, z]); this.lamps.push([x + w / 2, h * 0.75, z + d / 2 + 0.05]); this.cores.push({ r: Math.min(w, d) * 0.36, h: h * 0.7, x, y: h * 0.6 + 0.12, z, hot: '#ffd24a', cool: '#ff5a1f' }); return this;
  }
  drum(r: number, l: number, x: number, y: number, z: number, color: string, hot = '#c96a2b', cool = '#7fb3c9') {
    this.put(new THREE.CapsuleGeometry(r, l - 2 * r, 8, 32), color, x, y, z, 0, Math.PI / 2); this.solid(x, z, l / 2, r * 0.9, y - r, y + r);
    for (const s of [-1, 1]) { this.box(0.1, y - r * 0.5, r * 1.4, x + s * l * 0.27, 0, z, C.concrete); this.put(new THREE.TorusGeometry(r, 0.006, 5, 32), '#8f8d86', x + s * l * 0.27, y, z, Math.PI / 2); this.put(new THREE.TorusGeometry(r, 0.006, 5, 32), '#8f8d86', x + s * l * 0.12, y, z, Math.PI / 2); }
    for (const s of [-0.2, 0.05, 0.22]) { this.rod(0.02, 0.12, x + l * s, y + r + 0.04, z, C.steel); this.flange(0.02, x + l * s, y + r + 0.1, z, 'y'); }
    this.rod(0.05, 0.08, x, y, z + r + 0.02, C.steel, 'z', 18); this.rod(0.066, 0.015, x, y, z + r + 0.06, C.dark, 'z', 18); this.cores.push({ r: r * 0.8, h: l * 0.85, x, y, z, lying: true, hot, cool }); return this;
  }
  fans(x: number, z: number, n: number, y = 1.4) {
    const x1 = x + (n - 1) * 0.85; for (let i = 0; i <= n; i++) for (const t of [-0.42, 0.42]) { this.box(0.06, y, 0.06, x - 0.42 + i * 0.85, 0, z + t, C.dark); }
    for (const t of [-0.42, 0.42]) this.bit(n * 0.85, 0.05, 0.04, (x + x1) / 2, y - 0.05, z + t, C.dark);
    this.bit(n * 0.85, 0.09, 0.9, (x + x1) / 2, y + 0.18, z, '#6d7468'); for (let i = 0; i < n * 9; i++) this.bit(0.008, 0.1, 0.92, x - 0.4 + i * 0.094, y + 0.18, z, C.steel);
    for (const t of [-0.48, 0.48]) this.bit(n * 0.85, 0.12, 0.05, (x + x1) / 2, y + 0.165, z + t, C.green);
    for (let i = 0; i < n; i++) { const cx = x + i * 0.85; this.put(new THREE.CylinderGeometry(0.36, 0.33, 0.13, 28, 1, true), C.green, cx, y + 0.08, z); this.put(new THREE.CylinderGeometry(0.33, 0.36, 0.13, 28, 1, true).scale(-1, 1, 1), C.dark, cx, y + 0.08, z); for (let k = 0; k < 6; k++) this.bit(0.3, 0.008, 0.05, cx + Math.cos(k * 1.047) * 0.16, y + 0.06, z + Math.sin(k * 1.047) * 0.16, C.steel, -k * 1.047); this.rod(0.04, 0.1, cx, y - 0.02, z, C.blue); }
    return this;
  }
  pump(x: number, z: number) {
    const o = 0.12; this.box(0.4, 0.06, 0.16, x, o, z, C.concrete); this.bit(0.34, 0.02, 0.1, x, o + 0.06, z, C.dark);
    this.rod(0.042, 0.15, x - 0.09, o + 0.13, z, C.blue, 'x', 20); for (let i = 0; i < 6; i++) this.rod(0.046, 0.005, x - 0.14 + i * 0.02, o + 0.13, z, C.blue, 'x', 20); this.rod(0.034, 0.03, x - 0.18, o + 0.13, z, C.dark, 'x', 16);
    this.bit(0.05, 0.05, 0.05, x + 0.01, o + 0.1, z, C.rail); this.rod(0.05, 0.05, x + 0.08, o + 0.13, z, C.steel, 'x', 20);
    this.rod(0.018, 0.14, x + 0.16, o + 0.13, z, C.steel, 'x'); this.flange(0.018, x + 0.12, o + 0.13, z, 'x'); this.rod(0.015, 0.36, x + 0.08, o + 0.32, z, C.steel); this.flange(0.015, x + 0.08, o + 0.24, z, 'y'); this.flange(0.015, x + 0.08, o + 0.36, z, 'y');
    this.bit(0.05, 0.06, 0.05, x + 0.08, o + 0.27, z, C.dark); this.rod(0.005, 0.07, x + 0.08, o + 0.3, z + 0.05, C.steel, 'z', 6); this.put(new THREE.TorusGeometry(0.035, 0.005, 6, 18), C.red, x + 0.08, o + 0.3, z + 0.085); this.solid(x + 0.08, z, 0.03, 0.03, 0, 0.5); return this;
  }
  finish(): FieldModel {
    const geo = mergeGeometries(this.parts, false)!; geo.translate(0, -SINK, 0).scale(TILE, TILE, TILE);
    const p = (a: [number, number, number]): [number, number, number] => [a[0] * TILE, (a[1] - SINK) * TILE, a[2] * TILE], y = (v: number) => (v - SINK) * TILE;
    return { geo, stacks: this.stacks.map(p), lamps: this.lamps.map(p), flare: this.flare && p(this.flare), cores: this.cores.map(c => ({ ...c, r: c.r * TILE, h: c.h * TILE, x: c.x * TILE, y: y(c.y), z: c.z * TILE })),
      solids: this.solids.map(s => ({ x: s.x * TILE, z: s.z * TILE, hw: s.hw * TILE, hd: s.hd * TILE, r: s.r && s.r * TILE, y0: y(s.y0), y1: y(s.y1) })), decks: this.decks.map(d => ({ x: d.x * TILE, z: d.z * TILE, r0: d.r0 * TILE, r1: d.r1 * TILE, y: y(d.y + 0.012) })), ladders: this.ladders.map(l => ({ ...l, x: l.x * TILE, z: l.z * TILE, y0: y(l.y0), y1: y(l.y1 + 0.012) })) };
  }
}
const cache = new Map<string, FieldModel>();
export function fieldModel(type: string): FieldModel {
  const hit = cache.get(type); if (hit) return hit;
  const k = new FieldKit(), d = unit(type); k.box(d.w - 0.1, 0.12, d.h - 0.1, 0, 0, 0, '#8b877d'); drawUnit(type, k); const r = k.finish(); cache.set(type, r); return r;
}
