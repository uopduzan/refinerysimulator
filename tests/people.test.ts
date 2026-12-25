import { readFileSync, readdirSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { bytes, readHero } from '../src/render/hero';
import { Animator, Act, Clip, Motion, duty, stride } from '../src/field/motion';
import { addRig, rigs } from '../src/field/rig';
import { Car, SPEC } from '../src/field/vehicle';
import { Person, WORKERS } from '../src/field/people';
import { along, footpath, pitchTo, splash } from '../src/field/traffic';
import { Body, Site } from '../src/field/body';

const act = (o: Partial<Act> = {}): Act => ({ t: 1, v: 0, phase: 0, climb: 0, at: new THREE.Vector3(0, 1.2, -0.6), done: 0, turn: 0, seat: { hip: 1.2, floor: 0.7, helm: { ahead: 0.6, y: 1.36, r: 0.19, tilt: 0.5 } }, ...o });
describe('people and vehicles', () => {
  beforeAll(async () => { for (const f of readdirSync('assets/rigs')) addRig(f.slice(0, -5), await readHero(await bytes('data:,' + readFileSync('assets/rigs/' + f).toString('base64')))); });
  it('gives every moving model fine detail, whole weights, and the right limbs', () => {
    for (const [n, r] of rigs) { const tris = r.lods.map(g => g.index!.count / 3); expect(tris[0], n).toBeGreaterThan(50000); expect(tris[2], n).toBeLessThan(tris[0] * 0.45); const w = r.lods[0].attributes.skinWeight, j = r.lods[0].attributes.skinIndex; for (let i = 0; i < w.count; i += 97) { expect(w.getX(i) + w.getY(i) + w.getZ(i) + w.getW(i)).toBeCloseTo(1, 2); expect(Math.max(j.getX(i), j.getY(i), j.getZ(i), j.getW(i))).toBeLessThan(r.bones.names.length); } }
    for (const n of WORKERS) { const r = rigs.get(n)!, g = r.lods[0], j = g.attributes.skinIndex, w = g.attributes.skinWeight, p = g.attributes.position; let hands = 0; for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) > 0.5) { hands++; for (let k = 0; k < 4; k++) if (w.getComponent(i, k) > 0.1) expect(r.bones.names[j.getComponent(i, k)], `${n} hand`).toMatch(/fore|hand|grip/); } expect(hands).toBeGreaterThan(1000); }
    for (const n of Object.keys(SPEC)) expect(rigs.has(n), n).toBe(true);
  });
  it('keeps the standing foot in place while walking and running', () => {
    const m = new Motion(rigs.get('worker1')!.bones), a = new Animator(m);
    for (const v of [1.4, 3.8, 8]) { const p = a.pose, z: number[] = []; const D = duty(v), T = stride(v) / v; for (let k = 0.05; k < 0.5; k += 0.05) { const ph = D * k; m.clip('gait', p, act({ v, phase: ph })); m.solve(p); z.push(m.M[m.id.footL].z - v * ph * T); } expect(Math.max(...z) - Math.min(...z), `slip at ${v} m/s`).toBeLessThan(0.03); }
  });
  it('puts hands on what they hold and never breaks a pose', () => {
    const m = new Motion(rigs.get('worker2')!.bones), p = new Animator(m).pose; for (const c of ['idle', 'gait', 'climb', 'valve', 'clamp', 'panel', 'monitor', 'drive', 'talk', 'wave', 'point', 'inspect', 'fall'] as Clip[]) for (let t = 0; t < 3; t += 0.37) { m.clip(c, p, act({ t, phase: t % 1, v: 1.4, climb: t, done: t / 3 })); m.solve(p); for (const q of p.q) expect(q.length(), c).toBeCloseTo(1, 3); for (const v of m.M) { expect(Number.isFinite(v.x + v.y + v.z), c).toBe(true); expect(v.length(), c).toBeLessThan(2.6); } }
    const at = new THREE.Vector3(0, 1.1, -0.55); for (const c of ['valve', 'monitor'] as Clip[]) { m.clip(c, p, act({ at, done: 0.3 })); m.solve(p); for (const s of ['L', 'R']) expect(m.M[m.id['hand' + s]].distanceTo(at), `${c} ${s}`).toBeLessThan(0.45); }
  });
  it('seats a person with both hands on the wheel in every vehicle', () => {
    for (const s of Object.values(SPEC)) { const me = new Person('worker1', 1), a = me.act; a.seat = { hip: s.hip[1], floor: s.floor, helm: { ahead: s.helm[0] - s.hip[0], y: s.helm[1], r: s.helm[2], tilt: THREE.MathUtils.degToRad(s.tilt) } }; me.step(0.1, 'drive', { v: 0 }, true); const hub = new THREE.Vector3(0, a.seat.helm.y, -a.seat.helm.ahead); me.root.updateMatrixWorld(true); for (const h of ['handL', 'handR']) expect(me.where(h).distanceTo(hub), `${s.name} ${h}`).toBeLessThan(s.helm[2] + 0.16); expect(me.where('footR').y, s.name).toBeGreaterThan(s.floor); }
  });
  it('sprays water where it is aimed', () => { const o = new THREE.Vector3(0, 3.4, 0), t = new THREE.Vector3(30, 7, 0), a = pitchTo(30, 3.6), d = new THREE.Vector3(Math.cos(a), Math.sin(a), 0); expect(splash(o, d, t)).toBeLessThan(1); expect(splash(o, d.clone().negate(), t)).toBeGreaterThan(5); expect(along(o, d, 0).distanceTo(o)).toBe(0); });
  it('finds a way around a wall on foot, and drives into nothing', () => {
    const b = new Body(), wall = { x: 0, z: -5, hw: 6, hd: 0.5, y0: 0, y1: 3 }, site = { solids: [wall], ladders: [], units: [], w: 200, d: 200 } as unknown as Site; const path = footpath(b, site, 0, 0, 0, -10); expect(path.length).toBeGreaterThan(2); for (const [x, z] of path) expect(b.open(site, x, z)).toBe(true);
    for (const k of ['pickup', 'fireengine', 'forklift']) { const c = new Car(k); c.z = 12; for (let i = 0; i < 400; i++) c.drive(b, site, 1, 0, false, 0.02); expect(c.z, k).toBeGreaterThan(-5 + SPEC[k].long / 2 - 0.8); }
  });
});
