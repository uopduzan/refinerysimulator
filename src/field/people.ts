/** The people of the refinery: the player and the crew. Same bodies, different faces, clothes, and jobs. */
import * as THREE from 'three';
import { Act, Animator, Clip, Motion } from './motion';
import { Rig, rigs } from './rig';

const SKIN = ['#c98f6d', '#8a5a3c', '#e0ac88', '#5b3a28', '#b5764f', '#d79b76', '#70462f'], CLOTH = ['#27415e', '#27415e', '#3a4046', '#b5502a', '#2c4a3c'], HAIR = ['#1c1512', '#3a2618', '#0f0d0c', '#6b4a2a', '#7d7a75'], HAT = ['#f1efe6', '#f0c419', '#f1efe6', '#2f6db3', '#e8622a', '#3d9455'];
const motions = new Map<string, Motion>();
export const WORKERS = ['worker1', 'worker2', 'worker3', 'worker4'];
const V = () => new THREE.Vector3();
export interface Doing { v?: number; /** What the hands work on, in the world. */ at?: THREE.Vector3; done?: number; look?: THREE.Vector3 | null; climb?: number; turn?: number; floor?: (x: number, z: number) => number }
export class Person {
  rig: Rig; anim: Animator; act: Act; yaw = 0; private tablet: THREE.Group; private inv = new THREE.Matrix4();
  constructor(public kind: string, seed: number, colors?: string[]) {
    const data = rigs.get(kind) ?? rigs.values().next().value!, pick = (a: string[], k: number) => a[Math.floor(Math.abs(Math.sin(seed * 127.1 + k * 311.7) * 43758.5)) % a.length]; this.rig = new Rig(data, colors ?? [pick(SKIN, 1), pick(CLOTH, 2), pick(HAIR, 3), pick(HAT, 4)]); let m = motions.get(kind); if (!m) motions.set(kind, (m = new Motion(data.bones))); this.anim = new Animator(m);
    this.act = { t: seed * 7.3, v: 0, phase: 0, climb: 0, at: V(), done: 0, turn: 0, seat: { hip: 1, floor: 0.4, helm: { ahead: 0.5, y: 1.1, r: 0.19, tilt: 0.5 } } };
    this.tablet = new THREE.Group(); const box = (w: number, h: number, d: number, y: number, mat: THREE.Material) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); b.position.y = y; b.castShadow = true; this.tablet.add(b); }; box(0.19, 0.012, 0.26, 0, new THREE.MeshStandardMaterial({ color: '#17191b', roughness: 0.5 })); box(0.165, 0.002, 0.225, 0.0068, new THREE.MeshStandardMaterial({ color: '#0d2a33', emissive: '#4fb7cf', emissiveIntensity: 0.55, roughness: 0.08 })); this.tablet.visible = false; this.rig.root.add(this.tablet);
  }
  get root() { return this.rig.root; }
  place(x: number, y: number, z: number, yaw: number) { this.yaw = yaw; this.root.position.set(x, y, z); this.root.rotation.y = yaw; }
  /** Where a bone is in the world. */
  where(bone: string, out = V()) { return this.rig.by[bone].getWorldPosition(out); }
  step(dt: number, clip: Clip, d: Doing = {}, snap = false) {
    const a = this.act, r = this.root; a.t += dt; a.v = d.v ?? 0; a.done = d.done ?? 0; a.climb = d.climb ?? 0; a.turn = d.turn ?? 0; a.floor = d.floor; let look: THREE.Vector3 | null = null;
    if (d.at || d.look) { r.updateWorldMatrix(true, false); this.inv.copy(r.matrixWorld).invert(); if (d.at) a.at.copy(d.at).applyMatrix4(this.inv); if (d.look) { look = d.look.clone().applyMatrix4(this.inv); look.y -= 1.62; } }
    const p = this.anim.step(dt, clip, a, look, snap), B = this.anim.m.b.at, bones = this.rig.bones; bones[0].position.copy(B[0]).add(p.p); for (let i = 0; i < bones.length; i++) bones[i].quaternion.copy(p.q[i]);
    this.tablet.visible = this.anim.weight('inspect') > 0.6; if (this.tablet.visible) { const h = bones[this.anim.m.id.gripL]; h.updateWorldMatrix(true, false); const q = h.getWorldPosition(V()); r.worldToLocal(q); this.tablet.position.set(q.x + 0.1, q.y + 0.045, q.z - 0.01); this.tablet.rotation.set(0.75, 0, 0.06); }
  }
}
/** Finer models up close. Returns -1 when too far to matter. */
export function lodAt(d: number, detail: number, big: number) { const k = detail > 200 ? 1 : detail > 60 ? 0.6 : 0.3; return d < (4 + big * 1.6) * k ? 0 : d < (15 + big * 5) * k + 3 ? 1 : d < 130 + big * 60 ? 2 : -1; }
