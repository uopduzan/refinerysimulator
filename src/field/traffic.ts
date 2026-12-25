/** Trucks and people going about their work, and the pickup you can drive. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { TILE } from './asset';
import type { Body, Site, Solid } from './body';
import { E, GH, GW, Layout, N, PAD, S, WE, at, rnd } from './layout';
import { props, sceneryMaterial } from './scenery';

const DIRS = [[0, -1, N], [1, 0, E], [0, 1, S], [-1, 0, WE]] as const, open = (l: Layout, x: number, y: number, d: number) => x >= -PAD && y >= -PAD && x < GW - PAD && y < GH - PAD && (l.roads[at(x, y)] & DIRS[d][2]) !== 0;
/** Goes along the road from tile to tile, keeping to one side, and turns at random. */
export class Walker {
  tx = 0; ty = 0; from = 0; to = 0; t = 0; x = 0; z = 0; dx = 1; dz = 0; v = 0; wait = 0; private n = 0;
  constructor(public pace: number, public lane: number, private seed: number, public size: number) {}
  start(l: Layout, x: number, y: number) { this.tx = x; this.ty = y; const d = [0, 1, 2, 3].filter(d => open(l, x, y, d)); this.to = d[Math.floor(rnd(x, y, this.seed) * d.length)] ?? 0; this.from = d.includes((this.to + 2) % 4) ? this.to : (d.find(q => q !== this.to) ?? this.to) + 2 & 3; this.t = 0; this.pose(); }
  private next(l: Layout) {
    const nx = this.tx + DIRS[this.to][0], ny = this.ty + DIRS[this.to][1], back = (this.to + 2) % 4, d = [0, 1, 2, 3].filter(d => d !== back && open(l, nx, ny, d)); if (nx < -PAD || ny < -PAD || nx >= GW - PAD || ny >= GH - PAD || !l.roads[at(nx, ny)]) { this.from = this.to; this.to = back; return; }
    this.tx = nx; this.ty = ny; this.from = this.to; this.to = d.length ? d[Math.floor(rnd(nx, ny, this.seed + this.n++) * d.length)] : back;
  }
  private pose() {
    const a = DIRS[this.from], b = DIRS[this.to], cx = (this.tx + 0.5) * TILE, cz = (this.ty + 0.5) * TILE, L = this.lane, p0 = [cx - a[0] * 4 - a[1] * L, cz - a[1] * 4 + a[0] * L], p2 = [cx + b[0] * 4 - b[1] * L, cz + b[1] * 4 + b[0] * L], turn = (this.from + 2) % 4 === this.to, p1 = this.from === this.to ? [(p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2] : turn ? [cx + a[0] * 3, cz + a[1] * 3] : [cx - (a[1] + b[1]) * L, cz + (a[0] + b[0]) * L], t = this.t, u = 1 - t;
    this.x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]; this.z = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]; const dx = u * (p1[0] - p0[0]) + t * (p2[0] - p1[0]), dz = u * (p1[1] - p0[1]) + t * (p2[1] - p1[1]), n = Math.hypot(dx, dz) || 1; this.dx = dx / n; this.dz = dz / n; return n * 2;
  }
  step(l: Layout, dt: number, others: { x: number; z: number; size: number }[]) {
    let ahead = 99; for (const o of others) { if ((o as unknown) === this) continue; const ox = o.x - this.x, oz = o.z - this.z, f = ox * this.dx + oz * this.dz, s = Math.abs(ox * this.dz - oz * this.dx); if (f > 0 && s < 1.6 + o.size * 0.2) ahead = Math.min(ahead, f - (this.size + o.size) / 2); }
    const bend = this.from === this.to ? 1 : 0.5; let go = this.pace * bend * Math.min(1, Math.max(0, (ahead - 1.2) / 6)); if (go < 0.2) { this.wait += dt; if (this.wait > 6) go = this.pace * 0.3; if (this.wait > 9) this.wait = 0; } else if (this.wait < 6) this.wait = 0; else this.wait = Math.max(0, this.wait - dt * 2);
    this.v += (go - this.v) * Math.min(1, dt * 2); const len = this.pose(); this.t += (this.v * dt) / Math.max(2, len); if (this.t >= 1) { this.next(l); this.t = 0; } this.pose();
  }
}

/** The pickup you drive. Yaw 0 looks north, like the player. */
export class Car {
  x = 0; z = 0; yaw = 0; v = 0; steer = 0;
  drive(b: Body, site: Site, fwd: number, side: number, brake: boolean, dt: number) {
    const top = fwd < 0 ? 6 : 19, push = fwd * (Math.sign(fwd) === Math.sign(this.v) || !this.v ? 6.5 : 14); this.v += push * dt; this.v *= Math.exp(-dt * (brake ? 3.5 : fwd ? 0.12 : 0.7)); this.v = Math.max(-6, Math.min(top, this.v)); if (!fwd && Math.abs(this.v) < 0.15) this.v = 0;
    this.steer += (side - this.steer) * Math.min(1, dt * 7); const yaw = this.yaw - this.steer * this.v * dt * (0.16 / (1 + Math.abs(this.v) * 0.075)), nx = this.x - Math.sin(yaw) * this.v * dt, nz = this.z - Math.cos(yaw) * this.v * dt;
    if (this.clear(b, site, nx, nz, yaw) || !this.clear(b, site, this.x, this.z, this.yaw)) { this.x = nx; this.z = nz; const turn = yaw - this.yaw; this.yaw = yaw; return turn; } this.v *= -0.25; return 0;
  }
  clear(b: Body, site: Site, x: number, z: number, yaw: number) { const s = Math.sin(yaw), c = Math.cos(yaw), lim = site.limit; if (lim && (x < lim[0] || z < lim[1] || x > lim[2] || z > lim[3])) return false; for (const f of [-2.4, -1.2, 0, 1.2, 2.4]) for (const r of [-0.75, 0.75]) if (!b.open(site, x - s * f + c * r, z - c * f - s * r)) return false; return true; }
}

/** A person as five moving pieces instead of twenty. */
export function crewModel(man: { root: THREE.Group; legs: THREE.Group[]; arms: THREE.Group[] }) {
  const limbs = [...man.legs, ...man.arms], mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 }), pack = (g: THREE.Object3D) => mergeGeometries(g.children.filter(c => (c as THREE.Mesh).isMesh).map(c => { const m = c as THREE.Mesh, q = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone(), k = (m.material as THREE.MeshStandardMaterial).color, n = q.attributes.position.count, a = new Float32Array(n * 3); m.updateMatrix(); q.applyMatrix4(m.matrix); for (let i = 0; i < n; i++) k.toArray(a, i * 3); q.setAttribute('color', new THREE.BufferAttribute(a, 3)); q.deleteAttribute('uv'); return q; }))!;
  const body = pack(man.root), parts = limbs.map(pack); return () => { const root = new THREE.Group(), add = (g: THREE.BufferGeometry, p: THREE.Object3D) => { const m = new THREE.Mesh(g, mat); m.castShadow = true; p.add(m); return m; }; add(body, root); const ls = limbs.map((l, i) => { const g = add(parts[i], root); g.position.copy(l.position); return g; }); return { root, legs: ls.slice(0, 2), arms: ls.slice(2) }; };
}
type Person = ReturnType<ReturnType<typeof crewModel>>;

export class Traffic {
  group = new THREE.Group(); movers: Solid[] = []; car = new Car(); private fleet: { w: Walker; mesh: THREE.Mesh; lods: THREE.BufferGeometry[] }[] = []; private crew: { w: Walker; p: Person; stride: number }[] = []; private layout?: Layout; private mine?: THREE.Mesh; private beam = new THREE.SpotLight('#fff1d0', 0, 60, 0.55, 0.6, 1.2); private parked = false;
  constructor(private person: () => Person) { this.group.add(this.beam, this.beam.target); }
  private roads(l: Layout) { const o: [number, number][] = []; for (let y = l.y0; y < l.y1; y++) for (let x = l.x0; x < l.x1; x++) if (l.roads[at(x, y)]) o.push([x, y]); return o; }
  lay(l: Layout, b: Body, site: Site) {
    this.layout = l; const r = this.roads(l), put = (w: Walker, i: number) => { const q = r[Math.floor(rnd(i, 7, 50) * r.length)]; if (q) w.start(l, q[0], q[1]); };
    if (!this.fleet.length && r.length) {
      ['tanker', 'pickup', 'fireengine', 'tanker', 'forklift', 'pickup', 'car', 'tanker'].forEach((n, i) => { const m = props.get(n); if (!m?.lods) return; const mesh = new THREE.Mesh(m.lods[1], sceneryMaterial(m, n).material); mesh.scale.setScalar(TILE); mesh.castShadow = mesh.receiveShadow = true; this.group.add(mesh); const w = new Walker(n === 'forklift' ? 3 : n === 'tanker' ? 6.5 : 8, 1.4, i * 13 + 5, n === 'tanker' ? 13 : n === 'fireengine' ? 9 : 5); put(w, i); this.fleet.push({ w, mesh, lods: m.lods }); });
      for (let i = 0; i < 14; i++) { const p = this.person(), w = new Walker(1.35, i % 2 ? 3.35 : -3.35, i * 17 + 200, 0.6); this.group.add(p.root); put(w, 100 + i); this.crew.push({ w, p, stride: i }); }
      const m = props.get('pickup'); if (m?.lods) { const mat = sceneryMaterial(m, 'pickup').material; mat.color.set('#ffb648'); this.mine = new THREE.Mesh(m.lods[0], mat); this.mine.scale.setScalar(TILE); this.mine.castShadow = this.mine.receiveShadow = true; this.group.add(this.mine); }
    } else { this.fleet.forEach((f, i) => { if (!l.roads[at(f.w.tx, f.w.ty)]) put(f.w, i); }); this.crew.forEach((c, i) => { if (!l.roads[at(c.w.tx, c.w.ty)]) put(c.w, 100 + i); }); }
    if (this.parked && !this.car.clear(b, site, this.car.x, this.car.z, this.car.yaw)) this.parked = false;
  }
  /** Leave the pickup on the road closest to a point. */
  park(b: Body, site: Site, x: number, z: number) {
    if (this.parked || !this.layout) return; let best = 1e9; for (const [i, j] of this.roads(this.layout)) { const m = this.layout.roads[at(i, j)], ns = m === (N | S); if (!ns && m !== (E | WE)) continue; const px = (i + 0.5) * TILE + (ns ? 1.5 : 0), pz = (j + 0.5) * TILE + (ns ? 0 : 1.5), d = Math.hypot(px - x, pz - z), yaw = ns ? 0 : -Math.PI / 2; if (d < best && d > 5 && this.car.clear(b, site, px, pz, yaw)) { best = d; Object.assign(this.car, { x: px, z: pz, yaw, v: 0 }); this.parked = true; } }
  }
  frame(dt: number, day: number, eye: THREE.Vector3, me: { x: number; z: number } | null, driving: boolean, detail: number, ready: boolean) {
    if (!this.layout) return; const wheels = this.fleet.map(f => f.w), block = [...wheels, { x: this.car.x, z: this.car.z, size: 5 }, ...(me ? [{ x: me.x, z: me.z, size: 1.5 }] : [])]; this.movers = [];
    const people = detail > 200 ? 14 : detail > 60 ? 8 : 4, box = (x: number, z: number, dx: number, dz: number, l: number, h: number) => { const a = Math.abs(dx), b = Math.abs(dz); this.movers.push({ x, z, hw: (l * a + 2.4 * b) / 2, hd: (l * b + 2.4 * a) / 2, y0: 0, y1: h }); };
    for (const f of this.fleet) { if (ready) f.w.step(this.layout, dt, block); f.mesh.position.set(f.w.x, 0.02, f.w.z); f.mesh.rotation.y = Math.atan2(-f.w.dz, f.w.dx); const d = Math.hypot(f.w.x - eye.x, f.w.z - eye.z); f.mesh.geometry = f.lods[d < 35 && detail > 60 ? 0 : d < 120 ? 1 : 2]; if (d < 60) box(f.w.x, f.w.z, f.w.dx, f.w.dz, f.w.size, 3); }
    this.crew.forEach((c, i) => { const d = Math.hypot(c.w.x - eye.x, c.w.z - eye.z); if (ready) c.w.step(this.layout!, dt, [...wheels.filter(w => Math.hypot(w.x - c.w.x, w.z - c.w.z) < 4)]); c.p.root.visible = i < people && d < 170; if (!c.p.root.visible) return; c.p.root.position.set(c.w.x, -0.085, c.w.z); c.p.root.rotation.y = Math.atan2(-c.w.dx, -c.w.dz); c.stride += c.w.v * dt * 2.1; const s = Math.sin(c.stride) * Math.min(0.55, c.w.v * 0.4); c.p.legs.forEach((q, j) => (q.rotation.x = j ? s : -s)); c.p.arms.forEach((q, j) => (q.rotation.x = j ? -s : s)); });
    if (this.mine) { this.mine.visible = this.parked; const c = this.car; this.mine.position.set(c.x, 0.02, c.z); this.mine.rotation.y = c.yaw + Math.PI / 2; const s = Math.sin(c.yaw), k = Math.cos(c.yaw); this.beam.intensity = driving ? (1 - day) * 900 : 0; this.beam.position.set(c.x - s * 2.8, 1, c.z - k * 2.8); this.beam.target.position.set(c.x - s * 24, 0, c.z - k * 24); if (this.parked && !driving) box(c.x, c.z, -s, -k, 5.4, 1.7); }
  }
}
