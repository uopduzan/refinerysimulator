import { describe, expect, it } from 'vitest';
import { GH, GW, HIGHWAY, PAD, at, plan } from '../src/field/layout';
import { TILE } from '../src/field/asset';
import { tourPlant } from '../src/field/tour';
import info from '../assets/scenery.json';
import { unit } from '../src/sim/units';
import { HT, W, World } from '../src/sim/world';
import { simple } from '../src/sim/scenarios';

const big = ['bigtank', 'midtank', 'sphere', 'cooling', 'control', 'office', 'warehouse', 'workshop', 'firehouse', 'firewater', 'clarifier', 'substation', 'laydown', 'daytanks', 'bullets', 'trailers', 'skid', 'chemicals', 'analyzer', 'crane'];
const size = (n: string) => (info as Record<string, { w: number; d: number }>)[n];
const taken = (w: World) => { const s = new Set<number>(); for (const m of w.machines) { const z = w.size(unit(m.type), m.rot); for (let j = 0; j < z.h; j++) for (let i = 0; i < z.w; i++) s.add(at(m.x + i, m.y + j)); } for (const l of w.links) for (const p of l.path) s.add(at(p.x, p.y)); return s; };
const cells = (it: { name: string; x: number; z: number; turn: number }) => { const f = size(it.name), odd = Math.round(it.turn / (Math.PI / 2)) % 2 !== 0, w = Math.ceil((odd ? f.d : f.w) / TILE - 0.01), h = Math.ceil((odd ? f.w : f.d) / TILE - 0.01), x = Math.round(it.x / TILE - w / 2), y = Math.round(it.z / TILE - h / 2), o: number[] = []; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) o.push(at(x + i, y + j)); return o; };

describe('site layout', () => {
  const w = tourPlant(), l = plan(w), busy = taken(w);
  it('fills the plant without covering units, pipes, or roads', () => {
    const used = new Set<number>(); for (const it of l.items) if (big.includes(it.name)) for (const k of cells(it)) { expect(busy.has(k), `${it.name} on a unit or pipe`).toBe(false); expect(l.roads[k], `${it.name} on a road`).toBe(0); expect(used.has(k), `${it.name} overlaps`).toBe(false); used.add(k); }
    const names = new Set(l.items.map(i => i.name)); for (const n of big) expect(names, n).toContain(n); expect([...names].filter(n => !size(n) && !['car', 'pickup', 'forklift'].includes(n)), 'items without a model').toEqual([]);
  });
  it('gives nearly every unit a road to the gate', () => {
    const seen = new Set<number>(), todo = [at(HIGHWAY, 0)]; while (todo.length) { const k = todo.pop()!; if (seen.has(k)) continue; seen.add(k); const m = l.roads[k]; if (m & 1 && k >= GW) todo.push(k - GW); if (m & 2) todo.push(k + 1); if (m & 4 && k < GW * (GH - 1)) todo.push(k + GW); if (m & 8) todo.push(k - 1); }
    const cut: string[] = []; for (const m of w.machines) { const z = w.size(unit(m.type), m.rot); let ok = false; for (let j = -1; j <= z.h; j++) for (let i = -1; i <= z.w; i++) if (seen.has(at(m.x + i, m.y + j))) ok = true; if (!ok) cut.push(`${m.type} at ${m.x},${m.y}`); } /* pipes can wall a unit in; you can still walk there */ expect(cut.length, cut.join('; ')).toBeLessThan(w.machines.length * 0.2);
    for (const m of w.machines) { const z = w.size(unit(m.type), m.rot); for (let j = 0; j < z.h; j++) for (let i = 0; i < z.w; i++) expect(l.roads[at(m.x + i, m.y + j)]).toBe(0); }
  });
  it('is the same every time, and mostly stays put when something is built', () => {
    expect(plan(w).items).toEqual(l.items); const s = simple().w; s.cash = 1e6; const a = plan(s), r = s.build('tank', 50, 40); expect(typeof r).not.toBe('string'); const b = plan(s, a), key = (i: { name: string; x: number; z: number }) => `${i.name} ${i.x} ${i.z}`, now = new Set(b.items.map(key)), was = a.items.filter(i => big.slice(0, 16).includes(i.name)); expect(was.filter(i => now.has(key(i))).length).toBeGreaterThan(was.length * 0.9);
  });
  it('works for an empty site', () => { expect(plan(new World()).items.length).toBeGreaterThan(100); });
  if (process.env.REPORT) it('map', () => { const g = Array.from({ length: HT + 8 }, () => Array(W + 8).fill('.')); for (let y = -4; y < HT + 4; y++) for (let x = -4; x < W + 4; x++) if (l.roads[at(x, y)]) g[y + 4][x + 4] = '#'; else if (busy.has(at(x, y))) g[y + 4][x + 4] = '+'; for (const it of l.items) if (big.includes(it.name)) for (const k of cells(it)) g[Math.floor(k / GW) - PAD + 4][(k % GW) - PAD + 4] = it.name === 'bigtank' ? 'B' : it.name[0]; const n: Record<string, number> = {}; for (const i of l.items) n[i.name] = (n[i.name] ?? 0) + 1; process.stdout.write(g.map(r => r.join('')).join('\n') + '\n' + JSON.stringify(n) + '\n'); });
});
