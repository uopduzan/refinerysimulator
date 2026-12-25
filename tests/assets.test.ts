// The agreement between the 3D models and the game. Run after every delivery: npm run check:models
import { readFileSync } from 'fs';
import { describe, expect, it } from 'vitest';
import { BUMP, PORT_Y, Shape, TILE, asset, bodyHits, floorIn } from '../src/field/asset';
import { UNITS, unit } from '../src/sim/units';
import { files, load } from './models';

/** Every place a person can walk to from the ground, one square metre in four at a time. */
function reach(type: string, a: { shape: Shape; ladders: ReturnType<typeof asset>['ladders'] }) {
  const u = unit(type), S = 0.25, hw = u.w * TILE / 2, hd = u.h * TILE / 2, seen = new Set<string>(), todo: [number, number, number][] = [], used = new Set<number>(), tops = new Set<number>();
  const visit = (i: number, k: number, y: number) => { const key = `${i},${k},${Math.round(y * 5)}`; if (!seen.has(key)) { seen.add(key); todo.push([i, k, y]); } };
  for (let i = Math.floor(-hw / S); i <= hw / S; i++) for (const k of [Math.floor(-hd / S) - 2, Math.ceil(hd / S) + 2]) visit(i, k, 0);
  while (todo.length) {
    const [i, k, y] = todo.pop()!; for (const [di, dk] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = (i + di) * S, z = (k + dk) * S; if (Math.abs(x) > hw + 1 || Math.abs(z) > hd + 1) continue; const f = Math.max(0, floorIn(a.shape, x, z, y + 0.45)); if (f > y - 1 && !bodyHits(a.shape, x, z, f)) visit(i + di, k + dk, f); }
    a.ladders.forEach((l, n) => { if (used.has(n) || !l.up || y < l.y0 - 0.6 || y > l.y1 || Math.hypot(l.x - i * S, l.z - k * S) > 1.5) return; used.add(n); tops.add(n); visit(Math.round(l.up.x / S), Math.round(l.up.z / S), l.up.y); });
  }
  return { used, area: seen.size * S * S };
}
describe('delivered 3D models', () => {
  it('there is one for every unit in the game', () => { expect(files.sort()).toEqual(UNITS.map(u => u.type).sort()); });
  it('the surface shader still has the line the site view adjusts', () => { expect(readFileSync(new URL('../src/render/hero.ts', import.meta.url), 'utf8')).toContain(BUMP); });
  it.each(UNITS.map(u => u.type))('%s fits its slab, meets its pipes, and can be walked', async type => {
    const m = await load(type), u = unit(type), tris = m.lods!.map(g => g.index!.count / 3), b = m.lods![0].boundingBox!, a = asset(type, m), problems: string[] = [];
    if (!(tris[0] > tris[1] && tris[1] > tris[2])) problems.push(`detail levels do not get simpler: ${tris}`);
    if (Math.max(-b.min.x, b.max.x) > u.w / 2 + 0.05 || Math.max(-b.min.z, b.max.z) > u.h / 2 + 0.05) problems.push(`note: sticks out past its slab: x ${(b.min.x * TILE).toFixed(1)} to ${(b.max.x * TILE).toFixed(1)}, z ${(b.min.z * TILE).toFixed(1)} to ${(b.max.z * TILE).toFixed(1)}`);
    if (Math.max(-b.min.x, b.max.x) > u.w / 2 + 0.25 || Math.max(-b.min.z, b.max.z) > u.h / 2 + 0.25) problems.push('blocks the next tile');
    if (b.min.y < -0.02 || b.min.y > 0.02) problems.push(`does not stand on the ground: ${b.min.y}`);
    for (const p of [...u.ins, ...u.outs]) { const x = (p.dx > 0 ? 1 : -1) * (u.w / 2 * TILE - 0.35), z = (p.y + 0.5 - u.h / 2) * TILE; if (!a.shape.hit(x, z, PORT_Y + 0.85, PORT_Y + 1.25) || !a.shape.hit(x, z, PORT_Y - 1.25, PORT_Y - 0.85)) problems.push(`no pipe connection for ${p.name}`); }
    a.ladders.forEach((l, i) => { if (!l.up) problems.push(`note: ladder ${i} at ${l.x.toFixed(1)}, ${l.z.toFixed(1)}: nowhere to stand at the top, ${l.y1.toFixed(1)} m`); if (!l.down) problems.push(`note: ladder ${i}: nowhere to stand at the bottom, ${l.y0.toFixed(1)} m`); });
    const r = reach(type, a); a.ladders.forEach((l, i) => { if (l.up && !r.used.has(i)) problems.push(`note: ladder ${i} at ${l.x.toFixed(1)}, ${l.z.toFixed(1)} from ${l.y0.toFixed(1)} m cannot be reached on foot`); });
    if (process.env.REPORT) process.stdout.write(`${type}: ${tris.map(t => `${(t / 1000).toFixed(0)}k`).join(' / ')} triangles, ${a.ladders.length} ladders (${r.used.size} usable), ${r.area.toFixed(0)} m2 walkable, ${(a.shape.bits.length * 4 / 1e6).toFixed(1)} MB${problems.length ? '\n  ' + problems.join('\n  ') : ''}\n`);
    expect(problems.filter(p => !p.startsWith('note'))).toEqual([]);
  }, 60000);
});
