import { beforeAll, describe, expect, it } from 'vitest';
import { asset } from '../src/field/asset';
import type { Asset } from '../src/field/asset';
import { Body, Input, Site } from '../src/field/body';
import { load } from './models';

const still: Input = { fwd: 0, side: 0, run: false, jump: false }, walk = { ...still, fwd: 1 };
const go = (b: Body, s: Site, i: Input, sec: number) => { for (let t = 0; t < sec; t += 0.016) b.move(s, i, 0.016); };
const site = (a: Asset): Site => ({ solids: [], units: [{ shape: a.shape, x: 0, z: 0, co: 1, si: 0, r: 60 }], ladders: a.ladders, w: 400, d: 400 });
let cdu: Asset, tank: Asset; beforeAll(async () => { cdu = asset('cdu', await load('cdu')); tank = asset('tank', await load('tank')); });

describe('walking on delivered models', () => {
  it('walks up to a tank and stops at its wall', () => { const b = new Body(), s = site(tank); b.x = 3; b.z = 30; go(b, s, walk, 8); expect(Math.hypot(b.x, b.z)).toBeGreaterThan(10); expect(b.z).toBeLessThan(13); expect(b.y).toBeLessThan(0.6); });
  it('climbs every ladder of the crude column in turn, and comes down again', () => {
    const s = site(cdu), b = new Body(), ladders = cdu.ladders.filter(l => l.up && l.down); expect(ladders.length).toBeGreaterThan(12);
    for (const l of ladders) { b.x = l.down!.x; b.y = l.down!.y; b.z = l.down!.z; b.climbing = null; b.pitch = 0; b.grab(l); go(b, s, walk, (l.y1 - l.y0) / 3.4 + 0.2); expect(b.climbing, `ladder to ${l.y1}`).toBeNull(); go(b, s, still, 1); expect(Math.abs(b.y - l.y1), `standing at ${l.y1}`).toBeLessThan(0.8); b.grab(l); go(b, s, { ...still, fwd: -1 }, (l.y1 - l.y0) / 3.4 + 0.3); expect(b.y).toBeLessThan(l.y0 + 0.6); }
  });
  it('you cannot walk off the top platform', () => { const s = site(cdu), l = cdu.ladders.filter(l => l.up).sort((a, b) => b.y1 - a.y1)[0], b = new Body(); for (let k = 0; k < 12; k++) { Object.assign(b, { ...l.up!, yaw: k * 0.52, climbing: null, vy: 0 }); go(b, s, walk, 2); if (!b.climbing) expect(b.y, `direction ${k}`).toBeGreaterThan(l.y1 - 1.2); } });
});
