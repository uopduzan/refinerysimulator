import { readFileSync, readdirSync } from 'node:fs';
import { beforeAll, describe, expect, it } from 'vitest';
import info from '../assets/scenery.json';
import { Body } from '../src/field/body';
import type { Site } from '../src/field/body';
import { TILE } from '../src/field/asset';
import { WATER, height } from '../src/field/ground';
import { HIGHWAY, JETTY, SHORE, plan } from '../src/field/layout';
import { Scenery, props } from '../src/field/scenery';
import { tourPlant } from '../src/field/tour';
import { Car, Walker } from '../src/field/traffic';
import { readHero } from '../src/render/hero';

const dir = 'assets/scenery/', still = { fwd: 0, side: 0, run: false, jump: false };
const site: Site = { solids: [], units: [], ladders: [], w: 768, d: 480, ground: height, limit: [-280, -280, 1048, SHORE + 62] }, layout = plan(tourPlant());
beforeAll(async () => { for (const f of readdirSync(dir)) { const b = readFileSync(dir + f); props.set(f.slice(0, -5), await readHero(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer)); } new Scenery().lay(layout, site); });
const walk = (b: Body, x: number, z: number, sec: number) => { for (let t = 0; t < sec && Math.hypot(b.x - x, b.z - z) > 0.4; t += 0.02) { b.yaw = Math.atan2(-(x - b.x), -(z - b.z)); b.move(site, { ...still, fwd: 1 }, 0.02); } return Math.hypot(b.x - x, b.z - z); };
const from = (name: string, x: number, z: number) => { const i = layout.items.find(i => i.name === name)!, c = Math.cos(i.turn), s = Math.sin(i.turn); return [i.x + x * c + z * s, i.z - x * s + z * c] as const; };

describe('scenery', () => {
  it('has a light model for every asset, inside its plot', () => {
    for (const [n, a] of Object.entries(info)) { const m = props.get(n); expect(m, n).toBeTruthy(); const l = m!.lods!, tri = l.map(g => g.index!.count / 3), b = l[0].boundingBox!; expect(tri[2], n).toBeLessThan(3600); expect(tri[2], n).toBeLessThanOrEqual(tri[0]); if (a.w >= 8 && a.solid && !['ship', 'jetty', 'pylon'].includes(n)) { expect((b.max.x - b.min.x) * TILE, n + ' width').toBeLessThan(a.w + 0.6); expect((b.max.z - b.min.z) * TILE, n + ' depth').toBeLessThan(a.d + 0.6); } }
  });
  it('lets you walk through the control room door to a desk', () => { const b = new Body(); [b.x, b.z] = from('control', 5.6, 8); expect(walk(b, ...from('control', 5.6, 2), 6), 'through the door').toBeLessThan(0.5); expect(walk(b, ...from('control', 1.8, 1), 6), 'to the desk').toBeLessThan(0.5); });
  it('keeps you out of the water, but lets you walk the jetty', () => { const b = new Body(); b.x = 300; b.z = SHORE - 5; walk(b, 300, SHORE + 60, 30); expect(b.y).toBeGreaterThan(WATER); expect(b.z).toBeLessThan(SHORE + 20); const j = (JETTY + 0.5) * TILE; b.x = j + 1.5; b.z = SHORE - 8; b.y = 0; expect(walk(b, j + 1.5, SHORE + 44, 30)).toBeLessThan(0.5); expect(Math.abs(b.y)).toBeLessThan(0.2); });
  it('drives down the road, and a wall stops the pickup', () => {
    const b = new Body(), c = new Car(); c.x = (HIGHWAY + 0.5) * TILE; c.z = 100; for (let t = 0; t < 5; t += 0.02) c.drive(b, site, 1, 0, false, 0.02); expect(c.z).toBeLessThan(60); expect(c.v).toBeGreaterThan(10);
    [c.x, c.z] = from('office', 0, 16); c.yaw = layout.items.find(i => i.name === 'office')!.turn; c.v = 0; const start = [c.x, c.z]; let far = 0; for (let t = 0; t < 4; t += 0.02) { c.drive(b, site, 1, 0, false, 0.02); far = Math.max(far, Math.hypot(c.x - start[0], c.z - start[1])); } expect(far).toBeLessThan(10);
  });
  it('keeps trucks on the road', () => { const w = new Walker(8, 1.4, 5, 5); w.start(layout, HIGHWAY, 20); for (let t = 0; t < 300; t += 0.05) { w.step(layout, 0.05, []); let d = 99; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const x = Math.floor(w.x / TILE) + i, y = Math.floor(w.z / TILE) + j; if (layout.roads[(y + 40) * 176 + x + 40]) d = Math.min(d, Math.hypot((x + 0.5) * TILE - w.x, (y + 0.5) * TILE - w.z)); } expect(d).toBeLessThan(6); } });
});
