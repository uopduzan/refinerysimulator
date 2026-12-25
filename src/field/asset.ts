/**
 * Turns a delivered 3D model into something you can walk on. Nothing here is written per unit:
 * floors, stairs, handrails, and walls all come from the model's own shape, so a new version just works.
 */
import * as THREE from 'three';
import ladderData from '../../assets/ladders.json';
import { heroMaterial } from '../render/hero';
import type { HeroMaterial } from '../render/hero';
import type { Model } from '../render/models';

/** Metres in one blueprint tile, and the height of every pipe connection. Both are set by the models: see docs/MODELS.md. */
export const TILE = 8, PORT_Y = 2.56;
const RES = 0.125, LAYER = 0.1;

/** The space a model fills, as small cells: 12 cm across and 10 cm high. */
export class Shape {
  bits: Uint32Array; nx: number; nz: number; words: number; x0: number; z0: number; y0: number; top: number;
  constructor(geo: THREE.BufferGeometry, scale = TILE) {
    geo.computeBoundingBox(); const b = geo.boundingBox!, p = geo.attributes.position.array as Float32Array, ix = geo.index!.array;
    this.x0 = b.min.x * scale - RES; this.z0 = b.min.z * scale - RES; this.y0 = Math.min(0, b.min.y * scale); this.top = b.max.y * scale; this.nx = Math.ceil((b.max.x * scale - this.x0) / RES) + 2; this.nz = Math.ceil((b.max.z * scale - this.z0) / RES) + 2; this.words = Math.ceil((this.top - this.y0) / LAYER / 32) + 1; this.bits = new Uint32Array(this.nx * this.nz * this.words);
    const sx = scale / RES, sy = scale / LAYER, ox = this.x0 / RES, oy = this.y0 / LAYER, oz = this.z0 / RES;
    for (let t = 0; t < ix.length; t += 3) {
      const a = ix[t] * 3, c = ix[t + 1] * 3, d = ix[t + 2] * 3, ax = p[a] * sx - ox, ay = p[a + 1] * sy - oy, az = p[a + 2] * sx - oz, ux = p[c] * sx - ox - ax, uy = p[c + 1] * sy - oy - ay, uz = p[c + 2] * sx - oz - az, vx = p[d] * sx - ox - ax, vy = p[d + 1] * sy - oy - ay, vz = p[d + 2] * sx - oz - az;
      const n = Math.max(1, Math.ceil(Math.max(Math.abs(ux), Math.abs(uy), Math.abs(uz), Math.abs(vx), Math.abs(vy), Math.abs(vz), Math.abs(ux - vx), Math.abs(uy - vy), Math.abs(uz - vz)) * 1.2));
      for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) { const f = i / n, g = j / n, y = (ay + uy * f + vy * g + 1e-3) | 0; this.bits[(((az + uz * f + vz * g) | 0) * this.nx + ((ax + ux * f + vx * g) | 0)) * this.words + (y >> 5)] |= 1 << (y & 31); }
    }
  }
  private column(x: number, z: number) { const i = Math.floor((x - this.x0) / RES), k = Math.floor((z - this.z0) / RES); return i < 0 || k < 0 || i >= this.nx || k >= this.nz ? -1 : (k * this.nx + i) * this.words; }
  /** Empty a small space, so a ladder standing in the middle of a platform is not a wall. */
  clear(x: number, z: number, lo: number, hi: number) { const c = this.column(x, z); if (c < 0) return; for (let y = Math.max(0, Math.ceil((lo - this.y0) / LAYER)); y < Math.min(this.words * 32, (hi - this.y0) / LAYER); y++) this.bits[c + (y >> 5)] &= ~(1 << (y & 31)); }
  /** Is anything between two heights here? */
  hit(x: number, z: number, lo: number, hi: number) {
    const c = this.column(x, z); if (c < 0) return false; const a = Math.max(0, Math.floor((lo - this.y0) / LAYER)), b = Math.min(this.words * 32 - 1, Math.floor((hi - this.y0) / LAYER));
    for (let y = a; y <= b;) { const w = this.bits[c + (y >> 5)] >>> (y & 31); if (!w) { y = ((y >> 5) + 1) << 5; continue; } return y + (31 - Math.clz32(w & -w)) <= b; } return false;
  }
  /** Top of the highest surface at or below a height, or -1. */
  under(x: number, z: number, y: number) {
    const c = this.column(x, z); if (c < 0) return -1;
    for (let q = Math.min(this.words * 32 - 1, Math.floor((y - this.y0) / LAYER)); q >= 0;) { const w = this.bits[c + (q >> 5)] & (0xffffffff >>> (31 - (q & 31))); if (!w) { q = ((q >> 5) << 5) - 1; continue; } return this.y0 + ((q >> 5 << 5) + 32 - Math.clz32(w)) * LAYER; } return -1;
  }
}
const ROUND = Array.from({ length: 8 }, (_, i) => [Math.cos(i * Math.PI / 4), Math.sin(i * Math.PI / 4)]);
export const WIDE = 0.2, TALL = 1.7, STEP = 0.45;
export const floorIn = (s: Shape, x: number, z: number, y: number) => { let f = s.under(x, z, y); for (let i = 0; i < 8; i += 2) f = Math.max(f, s.under(x + ROUND[i][0] * 0.12, z + ROUND[i][1] * 0.12, y)); return f; };
export const bodyHits = (s: Shape, x: number, z: number, y: number) => s.hit(x, z, y + STEP + 0.05, y + TALL) || ROUND.some(([a, b]) => s.hit(x + a * WIDE, z + b * WIDE, y + STEP + 0.05, y + TALL));

export interface Spot { x: number; y: number; z: number }
/** `x`, `z` is where the climber's body is; `nx`, `nz` points at the rungs. `up` and `down` are places to stand at each end. */
export interface Ladder { x: number; z: number; y0: number; y1: number; nx: number; nz: number; up: Spot | null; down: Spot | null }
/** Nearest clear place to stand at a given height, with solid floor around the feet. */
function stand(s: Shape, x: number, z: number, y: number): Spot | null {
  // Prefer a roomy spot. On a narrow platform, take one with just enough floor for both feet.
  for (const [room, far] of [[0.3, 2.4], [0.14, 3]]) for (let r = 0; r < far; r += 0.12) for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r, f = Math.max(floorIn(s, px, pz, y + 0.35), y < 0.6 ? 0 : -1); if (f > y - 0.4 && (y < 0.6 || ROUND.every(([a, b]) => s.under(px + a * room, pz + b * room, y + 0.35) > f - 0.3)) && floorIn(s, px, pz, f + STEP) <= f + 0.05 && !bodyHits(s, px, pz, f)) return { x: px, y: f, z: pz }; } return null;
}
export interface Asset { model: Model; shape: Shape; ladders: Ladder[] }
const cache = new Map<string, { model: Model; asset: Asset }>();
export interface Rung { x: number; z: number; y0: number; y1: number; ox: number; oz: number }
export function asset(type: string, model: Model, given?: Rung[]): Asset {
  const hit = cache.get(type); if (hit?.model === model) return hit.asset;
  const shape = new Shape((model.lods?.[0] ?? indexed(model.geo))), rungs = given ?? (ladderData as Record<string, Rung[]>)[type] ?? [];
  for (const l of rungs) for (let u = -0.15; u <= 0.4; u += 0.1) for (let v = -0.5; v <= 0.51; v += 0.1) { const x = l.x + l.ox * u - l.oz * v, z = l.z + l.oz * u + l.ox * v; shape.clear(x, z, l.y0 + 0.15, l.y1 - 0.45); shape.clear(x, z, l.y1 + 0.1, l.y1 + 1.5); }
  const ladders = rungs.map(l => { const x = l.x + l.ox * 0.38, z = l.z + l.oz * 0.38; return { x, z, y0: l.y0, y1: l.y1, nx: -l.ox, nz: -l.oz, up: stand(shape, x, z, l.y1), down: stand(shape, x + l.ox * 0.2, z + l.oz * 0.2, l.y0) }; });
  const a = { model, shape, ladders }; cache.set(type, { model, asset: a }); return a;
}
const indexed = (g: THREE.BufferGeometry) => { if (g.index) return g; const c = g.clone(); c.setIndex([...Array(g.attributes.position.count).keys()]); return c; };

/** The model's own surface, adjusted because one unit of length is a metre here and a tile in the blueprint. */
export const BUMP = 'vec2(dFdx(sBump),dFdy(sBump))/8.';
export function siteMaterial(m: Model): HeroMaterial {
  const h = heroMaterial(m), base = h.material.onBeforeCompile; h.material.onBeforeCompile = (s, r) => { base.call(h.material, s, r); s.fragmentShader = s.fragmentShader.replace(BUMP, 'vec2(dFdx(sBump),dFdy(sBump))'); }; h.material.customProgramCacheKey = () => 'hero-site'; return h;
}
/** A copy in metres, for the construction hologram. */
export function metres(g: THREE.BufferGeometry) { const p = g.attributes.position.array, a = new Float32Array(p.length); for (let i = 0; i < p.length; i++) a[i] = p[i] * TILE; const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(a, 3)); o.setAttribute('normal', g.attributes.normal); o.setIndex(g.index); return o; }
