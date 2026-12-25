/** Vehicles: the shapes, the driver inside, and how the ones you drive handle. */
import * as THREE from 'three';
import type { Body, Site } from './body';
import { Person } from './people';
import { Rig, rigs } from './rig';

/** Seat and controls in the vehicle's own metres: x forward, y up, z to the right. */
interface Spec { name: string; hip: [number, number, number]; floor: number; helm: [number, number, number]; tilt: number; long: number; wide: number; top: number; push: number; bend: number; cam: number; back?: boolean }
export const SPEC: Record<string, Spec> = {
  pickup: { name: 'pickup', hip: [0.18, 0.97, -0.38], floor: 0.5, helm: [0.76, 1.13, 0.19], tilt: 28, long: 5.6, wide: 2, top: 19, push: 6.5, bend: 1, cam: 9 },
  car: { name: 'car', hip: [0.0, 0.8, -0.36], floor: 0.34, helm: [0.54, 1.0, 0.175], tilt: 28, long: 4.7, wide: 1.9, top: 22, push: 7, bend: 1, cam: 8 },
  fireengine: { name: 'fire engine', hip: [2.81, 1.55, -0.74], floor: 1.16, helm: [3.53, 1.885, 0.22], tilt: 50, long: 9.2, wide: 2.6, top: 16, push: 4.2, bend: 0.62, cam: 13 },
  tanker: { name: 'tanker', hip: [5.41, 1.57, -0.72], floor: 1.18, helm: [6.13, 1.945, 0.22], tilt: 50, long: 14, wide: 2.6, top: 14, push: 3, bend: 0.45, cam: 16 },
  forklift: { name: 'forklift', hip: [-0.3, 1.36, 0], floor: 0.62, helm: [0.3, 1.36, 0.17], tilt: 55, long: 3.8, wide: 1.3, top: 5.5, push: 3.5, bend: 2.1, cam: 6, back: true },
};
export const LIFT = 1.75;
export class Vehicle {
  rig: Rig; driver: Person | null = null; spec: Spec; private wheels: { b: THREE.Bone; r: number }[]; private steers: THREE.Bone[]; private axis: THREE.Vector3; private hitch = 0; steer = 0;
  constructor(public kind: string, paint: string) { this.spec = SPEC[kind]; this.rig = new Rig(rigs.get(kind)!, ['#fff', '#fff', '#fff', '#fff', paint]); const by = this.rig.by, at = this.rig.data.bones, h = (n: string) => at.at[at.names.indexOf(n)].y; this.wheels = Object.keys(by).filter(n => n.startsWith('wheel')).map(n => ({ b: by[n], r: h(n) })); this.steers = Object.keys(by).filter(n => n.startsWith('steer')).map(n => by[n]); const t = THREE.MathUtils.degToRad(this.spec.tilt); this.axis = new THREE.Vector3(-Math.cos(t), Math.sin(t), 0); }
  get root() { return this.rig.root; }
  seat(p: Person | null) { if (this.driver) this.root.remove(this.driver.root); this.driver = p; if (!p) return; const { hip, helm, floor, tilt } = this.spec; this.root.add(p.root); p.place(hip[0], 0, hip[2], -Math.PI / 2); p.act.seat = { hip: hip[1], floor, helm: { ahead: helm[0] - hip[0], y: helm[1], r: helm[2], tilt: THREE.MathUtils.degToRad(tilt) } }; }
  /** `steer` is positive to the right. `yaw` 0 looks north. */
  step(dt: number, x: number, z: number, yaw: number, v: number, steer: number, turned: number) {
    const r = this.root, by = this.rig.by; r.position.set(x, 0.02, z); r.rotation.y = yaw + Math.PI / 2; this.steer += (steer - this.steer) * Math.min(1, dt * 8); for (const w of this.wheels) w.b.rotation.z -= (v * dt) / w.r; for (const s of this.steers) s.rotation.y = this.steer * (this.spec.back ? 0.95 : -0.5);
    by.helm.quaternion.setFromAxisAngle(this.axis, -this.steer * 1.9); if (by.trailer) { this.hitch += -turned - (v * dt * Math.sin(this.hitch)) / 6.6; this.hitch = Math.max(-1.1, Math.min(1.1, this.hitch)); by.trailer.rotation.y = this.hitch; } if (this.driver) this.driver.step(dt, 'drive', { v, turn: this.steer });
  }
  signals(head: number, brake: number, beacon: number) { this.rig.tints.uSignal.value.set(head, brake, beacon); }
  /** Raise the forks: the inner mast goes up with them once they reach its top. */
  lift(h: number) { const by = this.rig.by, at = this.rig.data.bones, y = (n: string) => at.at[at.names.indexOf(n)].y; if (!by.forks) return; const inner = Math.max(0, h - 0.95), y0 = y('inner') - y('mast'); by.inner.position.y = y0 + inner; by.forks.position.y = y('forks') - y('inner') + Math.min(h, 0.95); }
  /** Aim the roof monitor along a direction in the world. Returns where the water leaves. */
  aim(d: THREE.Vector3) { const by = this.rig.by; if (!by.turret) return null; const local = d.clone().applyQuaternion(this.root.quaternion.clone().invert()); by.turret.rotation.y = Math.atan2(-local.z, local.x); by.nozzle.rotation.z = Math.atan2(local.y, Math.hypot(local.x, local.z)); by.nozzle.updateWorldMatrix(true, false); return new THREE.Vector3(1.1, 0, 0).applyMatrix4(by.nozzle.matrixWorld); }
}

/** A vehicle the player can drive. Yaw 0 looks north, like the player. */
export class Car {
  x = 0; z = 0; yaw = 0; v = 0; steer = 0; brake = false; height = 0; water = false; spec: Spec;
  constructor(public kind = 'pickup') { this.spec = SPEC[kind]; }
  drive(b: Body, site: Site, fwd: number, side: number, brake: boolean, dt: number) {
    const { top, push: acc, bend } = this.spec, max = fwd < 0 ? Math.min(6, top) : top, same = Math.sign(fwd) === Math.sign(this.v) || !this.v; this.brake = brake || (fwd !== 0 && !same); this.v += fwd * (same ? acc : 14) * dt; this.v *= Math.exp(-dt * (brake ? 3.5 : fwd ? 0.12 : 0.7)); this.v = Math.max(-Math.min(6, top), Math.min(max, this.v)); if (!fwd && Math.abs(this.v) < 0.15) this.v = 0;
    this.steer += (side - this.steer) * Math.min(1, dt * 7); const yaw = this.yaw - this.steer * this.v * dt * bend * (0.16 / (1 + Math.abs(this.v) * 0.075)), nx = this.x - Math.sin(yaw) * this.v * dt, nz = this.z - Math.cos(yaw) * this.v * dt;
    if (this.clear(b, site, nx, nz, yaw) || !this.clear(b, site, this.x, this.z, this.yaw)) { this.x = nx; this.z = nz; const turn = yaw - this.yaw; this.yaw = yaw; return turn; } this.v *= -0.25; return 0;
  }
  clear(b: Body, site: Site, x: number, z: number, yaw: number) { const s = Math.sin(yaw), c = Math.cos(yaw), lim = site.limit, L = this.spec.long / 2 - 0.4, W = this.spec.wide / 2 - 0.25, n = Math.ceil(L / 1.2); if (lim && (x < lim[0] || z < lim[1] || x > lim[2] || z > lim[3])) return false; for (let i = -n; i <= n; i++) for (const r of [-W, W]) { const f = (i / n) * L; if (!b.open(site, x - s * f + c * r, z - c * f - s * r)) return false; } return true; }
  /** How far a point is from the bodywork. */
  gap(x: number, z: number) { const dx = x - this.x, dz = z - this.z, s = Math.sin(this.yaw), c = Math.cos(this.yaw); return Math.hypot(Math.max(0, Math.abs(-dx * s - dz * c) - this.spec.long / 2), Math.max(0, Math.abs(dx * c - dz * s) - this.spec.wide / 2)); }
}
