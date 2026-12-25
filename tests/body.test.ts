import { describe, expect, it } from 'vitest';
import { Body, Input, Site } from '../src/field/body';
import { fieldModel } from '../src/field/kit';
import { UNITS } from '../src/sim/units';

const still: Input = { fwd: 0, side: 0, run: false, jump: false }, walk = { ...still, fwd: 1 };
const site = (type: string): Site => { const m = fieldModel(type); return { solids: m.solids.map(s => ({ ...s, x: s.x + 100, z: s.z + 100 })), decks: m.decks.map(s => ({ ...s, x: s.x + 100, z: s.z + 100 })), ladders: m.ladders.map(s => ({ ...s, x: s.x + 100, z: s.z + 100 })), w: 400, d: 400 }; };
const go = (b: Body, s: Site, i: Input, sec: number) => { for (let t = 0; t < sec; t += 0.016) b.move(s, i, 0.016); };

describe('walking the site', () => {
  it('every blueprint unit has a field version', () => { for (const u of UNITS) expect(fieldModel(u.type).geo.attributes.position.count, u.type).toBeGreaterThan(200); });
  it('walks across open ground and stops at a vessel', () => {
    const s = site('cdu'), c = s.solids.filter(q => q.r && q.y1 > 30).sort((a, b) => b.y1 - a.y1)[0], b = new Body(); b.x = c.x + 1.5; b.z = c.z - 40; b.yaw = Math.PI;
    go(b, { ...s, solids: [c], ladders: [], decks: [] }, walk, 14); expect(Math.hypot(b.x - c.x, b.z - c.z)).toBeGreaterThan(c.r! + 0.3); expect(b.z).toBeGreaterThan(c.z - 10);
  });
  it('climbs the crude column, stays on the top deck, and can climb down again', () => {
    const s = site('cdu'), l = s.ladders.slice().sort((a, b) => b.y1 - a.y1)[0], b = new Body(); b.x = l.x; b.z = l.z + 1; b.grab(l);
    go(b, s, walk, l.y1 / 3.4 + 1.5); expect(b.y).toBeCloseTo(l.y1, 1); expect(b.climbing).toBeNull();
    for (let k = 0; k < 8; k++) { b.yaw += 0.9; go(b, s, walk, 1.5); } expect(b.y).toBeCloseTo(l.y1, 1);
    b.grab(l); go(b, s, { ...still, fwd: -1 }, l.y1 / 3.4 + 2); expect(b.y).toBeLessThan(0.3);
  });
});
