/** Every unit is built from a small set of parts: vessels, columns, stairs, furnaces, exchangers. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { unit } from '../sim/units';
import { heroes } from './hero';

export interface Core { r: number; h: number; x: number; y: number; z: number; lying?: boolean; hot: string; cool: string }
export interface Model { geo: THREE.BufferGeometry; cores: Core[]; stacks: [number, number, number][]; lamps: [number, number, number][]; top: number; flare?: [number, number, number]; /** Detail levels, finest first, on units made in Blender. */ lods?: THREE.BufferGeometry[]; /** Skeleton of a person or vehicle: name, parent, and place in tiles. */ bones?: [string, number, [number, number, number]][] }

export const C = { steel: '#b9b6ad', white: '#dcd8cc', dark: '#5b5a57', rail: '#e3b21c', rust: '#8a5236', concrete: '#8d8a82', brick: '#9a5a3f', green: '#5f7f63', blue: '#4f7590', red: '#a8412f', black: '#2f2e2d' };
export class Kit {
  parts: THREE.BufferGeometry[] = []; cores: Core[] = []; stacks: [number, number, number][] = []; lamps: [number, number, number][] = []; top = 1; flare?: [number, number, number];
  put(g: THREE.BufferGeometry, color: string, x: number, y: number, z: number, ry = 0, rz = 0, rx = 0) {
    g = g.index ? g.toNonIndexed() : g; g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(1, 1, 1)));
    const c = new THREE.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3);
    g.setAttribute('color', new THREE.BufferAttribute(a, 3)); this.parts.push(g); return this;
  }
  box(w: number, h: number, d: number, x: number, y: number, z: number, color: string, ry = 0) { return this.put(new THREE.BoxGeometry(w, h, d), color, x, y + h / 2, z, ry); }
  cyl(r: number, h: number, x: number, y: number, z: number, color: string, r2 = r, seg = 20) { return this.put(new THREE.CylinderGeometry(r2, r, h, seg), color, x, y + h / 2, z); }
  dome(r: number, x: number, y: number, z: number, color: string, k = 0.5) { const g = new THREE.SphereGeometry(r, 20, 8, 0, Math.PI * 2, 0, Math.PI / 2); g.scale(1, k, 1); return this.put(g, color, x, y, z); }
  ring(r: number, x: number, y: number, z: number, color: string, t = 0.035) { return this.put(new THREE.TorusGeometry(r, t, 5, 24), color, x, y, z, 0, 0, Math.PI / 2); }
  /** Horizontal drum along x. */
  drum(r: number, l: number, x: number, y: number, z: number, color: string, hot = '#c96a2b', cool = '#7fb3c9') {
    this.put(new THREE.CapsuleGeometry(r, l - 2 * r, 6, 16), color, x, y, z, 0, Math.PI / 2);
    for (const s of [-1, 1]) this.box(0.12, y, r * 1.5, x + s * l * 0.28, 0, z, C.concrete); this.cores.push({ r: r * 0.8, h: l * 0.85, x, y, z, lying: true, hot, cool }); return this;
  }
  /** Upright vessel with platforms, a ladder, and an overhead line. */
  column(r: number, h: number, x: number, z: number, color: string, decks: number, hot = '#ff6a2b', cool = '#5fb7d6') {
    this.cyl(r * 1.15, 0.25, x, 0, z, C.concrete).cyl(r, h, x, 0.25, z, color).dome(r, x, h + 0.25, z, color, 0.7);
    for (let i = 1; i <= decks; i++) { const y = 0.25 + (h * i) / (decks + 0.35); this.cyl(r + 0.2, 0.05, x, y, z, C.dark).ring(r + 0.2, x, y + 0.24, z, C.rail, 0.022).ring(r + 0.2, x, y + 0.13, z, C.rail, 0.014); if (i % 2) this.lamps.push([x + r + 0.22, y + 0.3, z + 0.1]); }
    this.box(0.09, h, 0.16, x + r + 0.05, 0.25, z + r * 0.35, C.rail); this.cyl(0.09, h * 0.92, x - r - 0.12, 0.25, z, C.steel, 0.09, 8);
    this.cores.push({ r: r * 0.86, h: h * 0.95, x, y: 0.25 + h * 0.48, z, hot, cool }); this.top = Math.max(this.top, h + 0.6); return this;
  }
  furnace(w: number, d: number, h: number, x: number, z: number, stack = 3.2) {
    this.box(w, h, d, x, 0.12, z, C.brick).box(w * 0.72, 0.5, d * 0.72, x, h + 0.12, z, C.dark).cyl(0.2, stack, x, h + 0.5, z, C.steel, 0.16, 12).ring(0.2, x, h + stack * 0.75, z, C.red, 0.05);
    for (let i = -1; i <= 1; i++) this.box(0.1, h * 0.8, 0.06, x + i * w * 0.3, 0.2, z + d / 2 + 0.02, C.dark);
    this.stacks.push([x, h + 0.5 + stack, z]); this.cores.push({ r: Math.min(w, d) * 0.36, h: h * 0.8, x, y: h * 0.5 + 0.1, z, hot: '#ffd24a', cool: '#ff5a1f' }); this.top = Math.max(this.top, h + stack + 0.6); return this;
  }
  fans(x: number, z: number, n: number, y = 1.4) {
    for (let i = 0; i < n; i++) { const cx = x + i * 0.85; this.box(0.8, 0.22, 0.95, cx, y, z, C.green).cyl(0.33, 0.12, cx, y + 0.22, z, C.dark, 0.33, 14).cyl(0.26, 0.03, cx, y + 0.35, z, C.steel, 0.26, 8); }
    for (const s of [-0.35, (n - 1) * 0.85 + 0.35]) for (const t of [-0.4, 0.4]) this.box(0.07, y, 0.07, x + s, 0, z + t, C.dark); return this;
  }
  pump(x: number, z: number) { return this.box(0.55, 0.1, 0.3, x, 0, z, C.concrete).box(0.28, 0.2, 0.2, x - 0.1, 0.1, z, C.blue).cyl(0.12, 0.2, x + 0.18, 0.1, z, C.steel, 0.12, 10); }
  /** Built only by the full-size field kit. */
  ladder(_x: number, _z: number, _y0: number, _y1: number) { return this; }
  catwalk(_x: number, _z: number, _y: number, _r0: number, _r1: number) { return this; }
  done(): Model {
    const geo = mergeGeometries(this.parts, false)!; return { geo, cores: this.cores, stacks: this.stacks, lamps: this.lamps, top: this.top, flare: this.flare };
  }
}

const recipes: Record<string, (k: Kit) => void> = {
  terminal: k => { k.box(1.1, 0.8, 1.0, -0.7, 0.12, -0.7, C.white).box(1.2, 0.08, 1.1, -0.7, 0.92, -0.7, C.red).cyl(0.2, 1.0, 0.2, 0.1, 0.35, C.dark).drum(0.26, 1.9, 0, 0.55, 0.35, C.steel, '#7a4a26', '#b57a3f').pump(-0.6, 1.0).pump(0.5, 1.0).cyl(0.04, 2, -1.2, 0, -1.2, C.steel, 0.04, 6); k.lamps.push([-1.2, 2.05, -1.2]); k.top = 1.8; },
  cdu: k => { k.furnace(1.35, 1.5, 1.5, -1.15, 1.9, 2.8).column(0.72, 6.4, 0.25, -0.1, C.white, 5).column(0.26, 2.6, 1.35, 0.4, C.steel, 1).column(0.26, 2.6, 1.35, 1.25, C.steel, 1).fans(-1.35, -2.35, 3).drum(0.3, 1.5, -1.05, 0.65, -1.2, C.steel).pump(0.2, 2.5).pump(1.1, 2.5); },
  dock: k => { k.box(2.7, 0.18, 1.0, 0, 0, 0.75, C.concrete).box(0.5, 0.5, 0.8, 1.05, 0.28, 0.75, C.red).cyl(0.36, 0, 0, 0, 0, C.dark); k.drum(0.34, 1.75, -0.15, 0.72, 0.75, C.white, '#e3b21c', '#f3dc8a').box(0.14, 1.7, 0.14, -0.9, 0, -0.35, C.rail).box(0.14, 1.7, 0.14, 0.7, 0, -0.35, C.rail).box(1.9, 0.12, 0.3, -0.1, 1.6, -0.35, C.rail).cyl(0.06, 0.9, -0.1, 0.85, -0.2, C.dark, 0.06, 8).box(0.7, 0.75, 0.6, 1.0, 0, -0.95, C.white).box(0.8, 0.07, 0.7, 1, 0.75, -0.95, C.blue); k.lamps.push([-0.1, 1.75, -0.3]); k.top = 1.9; },
  tank: k => { k.cyl(1.38, 0.1, 0, 0, 0, C.concrete, 1.38, 36); const wall = new THREE.CylinderGeometry(1.28, 1.28, 1.7, 40, 1, true); k.put(wall, C.white, 0, 0.95, 0); const inner = new THREE.CylinderGeometry(1.24, 1.24, 1.7, 40, 1, true); inner.scale(-1, 1, 1); k.put(inner, C.dark, 0, 0.95, 0); k.ring(1.28, 0, 1.8, 0, C.rail, 0.035).ring(1.3, 0, 1.2, 0, C.steel, 0.025); for (let i = 0; i < 9; i++) k.box(0.3, 0.04, 0.14, Math.cos(2.2 - i * 0.14) * 1.42, 0.25 + i * 0.17, Math.sin(2.2 - i * 0.14) * 1.42, C.rail, -(2.2 - i * 0.14)); k.lamps.push([0, 1.9, 1.28]); k.catwalk(0, 0, 1.75, 1.28, 1.46).ladder(0, 1.46, 0.1, 1.75); k.top = 2; },
  flare: k => { k.box(0.9, 0.12, 0.9, 0, 0, 0, C.concrete).cyl(0.13, 6.6, 0, 0.1, 0, C.steel, 0.1, 12).cyl(0.2, 0.35, 0, 6.6, 0, C.dark, 0.16, 12); for (let i = 0; i < 3; i++) { const a = i * 2.094 + 0.5; k.box(0.05, 5, 0.05, Math.cos(a) * 0.3, 0, Math.sin(a) * 0.3, C.red).ring(0.3, 0, 1.2 + i * 1.5, 0, C.white, 0.025); } k.cyl(0.24, 0.8, 0.6, 0, 0.6, C.steel); k.flare = [0, 6.95, 0]; k.top = 7; },
  reformer: k => { for (let i = 0; i < 3; i++) { k.furnace(1.0, 1.1, 1.25, -1.7 + i * 1.35, -1.05, 2.2 - i * 0.2).column(0.38, 2.7, -1.7 + i * 1.35, 0.55, C.steel, 1, '#ff8a3a', '#ffd9a0'); } k.column(0.3, 3.5, 2.0, 0.5, C.white, 2).drum(0.26, 1.4, 1.2, 0.55, 1.55, C.steel).pump(-1.5, 1.6).pump(-0.6, 1.6); },
  blender: k => { for (let i = 0; i < 4; i++) k.cyl(0.24, 1.0, -0.85, 0.1, -1.5 + i, [C.red, C.rail, C.blue, C.green][i]).dome(0.24, -0.85, 1.1, -1.5 + i, C.steel); k.box(1.15, 0.1, 3.5, 0.45, 0, 0, C.concrete).drum(0.45, 1.5, 0.45, 0.85, -0.5, C.white, '#ff7d6b', '#ffc94d').box(0.8, 0.8, 0.9, 0.5, 0.1, 1.1, C.white).box(0.9, 0.07, 1, 0.5, 0.9, 1.1, C.dark).pump(0.4, 0.3); k.lamps.push([0.5, 1.1, 1.6]); k.top = 1.6; },
  hydrotreater: k => { k.furnace(1.05, 1.05, 1.2, -1.2, 1.15, 2).column(0.5, 3.6, 0.1, 0.1, C.steel, 2, '#ffb24a', '#e8f6ff').column(0.28, 3.0, 1.3, 0.3, C.white, 2).drum(0.28, 1.5, 0.9, 0.6, 1.45, C.steel).fans(-0.9, -1.4, 3).pump(-1.4, -0.2); },
  h2plant: k => { k.furnace(1.6, 1.2, 1.9, -0.4, -0.55, 2.2).column(0.24, 2.6, 0.9, -0.7, C.white, 1); for (let i = 0; i < 4; i++) k.cyl(0.2, 1.3, -0.9 + i * 0.55, 0.1, 0.85, C.white).dome(0.2, -0.9 + i * 0.55, 1.4, 0.85, C.blue); },
  sulfur: k => { k.column(0.32, 3.2, -0.75, -0.6, C.white, 2, '#c6e03a', '#f3f7c0').drum(0.36, 1.9, 0.2, 0.65, 0.7, C.steel, '#ffcf2a', '#c6e03a').cyl(0.12, 3.6, 1.0, 0.1, -0.9, C.steel, 0.1, 10).box(0.8, 0.35, 0.6, 0.35, 0, -0.45, '#e8cf2e'); k.stacks.push([1, 3.7, -0.9]); },
  gasplant: k => { k.column(0.32, 4.4, -0.7, -0.9, C.white, 3, '#6fb7ff', '#e8f6ff').column(0.28, 3.7, 0.35, -0.9, C.white, 2, '#6fb7ff', '#e8f6ff').column(0.24, 3.0, 1.1, -0.2, C.white, 2, '#6fb7ff', '#e8f6ff').drum(0.3, 1.7, -0.2, 0.6, 1.35, C.steel).fans(-0.9, 0.45, 2); },
  vacuum: k => { k.furnace(1.15, 1.3, 1.35, -1.2, 1.0, 2.2).column(0.4, 0.9, 0.35, -0.2, C.dark, 0); k.cyl(0.4, 0.5, 0.35, 1.1, -0.2, C.white, 0.95).column(0.95, 0, 0.35, -0.2, C.white, 0); k.cyl(0.95, 2.1, 0.35, 1.6, -0.2, C.white).cyl(0.95, 0.5, 0.35, 3.7, -0.2, C.white, 0.42).cyl(0.42, 0.9, 0.35, 4.2, -0.2, C.white).dome(0.42, 0.35, 5.1, -0.2, C.white); for (const y of [1.7, 2.7, 3.6]) k.cyl(1.15, 0.05, 0.35, y, -0.2, C.dark).ring(1.15, 0.35, y + 0.24, -0.2, C.rail, 0.022); k.cores = k.cores.filter(c => c.h > 0.5); k.cores.push({ r: 0.8, h: 3.2, x: 0.35, y: 2.8, z: -0.2, hot: '#ff6a2b', cool: '#b07a2e' }); k.pump(1.3, 1.5).pump(0.5, 1.5); k.lamps.push([1.5, 3.0, 0]); k.top = 5.6; },
  fcc: k => { k.column(1.05, 3.2, -1.35, -0.4, C.steel, 2, '#ff4a1f', '#ffb24a').column(0.62, 5.6, 0.35, -0.7, C.white, 3, '#ff8a3a', '#ffe08a').column(0.6, 5.0, 2.0, -0.4, C.white, 4).fans(0.4, 1.7, 3).cyl(0.17, 5.4, -2.5, 0.1, -1.7, C.steel, 0.14, 12).ring(0.17, -2.5, 4.9, -1.7, C.red, 0.05).pump(-1.6, 1.7).pump(-0.7, 1.7); k.box(1.9, 0.2, 0.2, -0.5, 2.3, 0.1, C.brick).box(1.7, 0.2, 0.2, -0.5, 3.6, -0.6, C.brick); k.stacks.push([-2.5, 5.5, -1.7]); },
  alky: k => { k.drum(0.42, 2.6, -0.4, 0.75, 1.2, C.green, '#ff9ed2', '#8fd3f0').drum(0.36, 2.2, -0.5, 0.7, 0.2, C.green, '#ff9ed2', '#8fd3f0').column(0.36, 4.6, 1.2, -0.9, C.white, 3, '#ff9ed2', '#8fd3f0').column(0.28, 3.4, 0.2, -1.1, C.white, 2, '#ff9ed2', '#8fd3f0').fans(-1.5, -1.3, 1); },
};
export const drawUnit = (type: string, k: Kit) => recipes[type](k);
const cache = new Map<string, Model>();
export function model(type: string): Model {
  const hit = heroes.get(type) ?? cache.get(type); if (hit) return hit;
  const k = new Kit(), d = unit(type); k.box(d.w - 0.16, 0.12, d.h - 0.16, 0, 0, 0, '#77746c').box(d.w - 0.3, 0.02, d.h - 0.3, 0, 0.12, 0, '#8b877d');
  recipes[type](k); const m = k.done(); cache.set(type, m); return m;
}
