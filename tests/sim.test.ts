import { describe, expect, it } from 'vitest';
import { crudeMaterial } from '../src/sim/data';
import { FIRST_LIQUID, IX, V, add, distill, empty, mass, props, put, scaled, vol } from '../src/sim/material';
import { complex, simple, topping } from '../src/sim/scenarios';
import { unit } from '../src/sim/units';
import { Machine, World } from '../src/sim/world';

const run = (w: World, days: number) => { for (let i = 0; i < days * 600; i++) w.step(); };
/** Run one unit on a fixed feed, outside any plant. */
function lab(type: string, feeds: ReturnType<typeof empty>[], set: Record<string, number> = {}) {
  const w = new World(); w.sandbox = true; w.cash = 1e6; const m = w.build(type, 10, 10) as Machine; Object.assign(m.set, set);
  feeds.forEach((f, i) => { m.ins[i].m = f; });
  const p = unit(type).plan!(m, 0.01, w); if (typeof p === 'string') throw new Error(p);
  const fed = feeds.reduce((a, f, i) => a + mass(f) * (p.take[i] / vol(f)), 0), made = p.outs.reduce((a, o) => a + mass(o), 0);
  return { ...p, fed, made, m };
}
const h2 = () => { const m = empty(); put(m, IX.H2, 5, 0.07, 0, 92.5); return m; };

describe('book problems', () => {
  it('finds the 658°F gas oil end point (Leffler ch. 4, exercise 2)', () => {
    // Composite of 170 MB/D West Texas and 30 MB/D Louisiana: 37.6 MB/D boils between 500 and 750°F.
    const m = empty(); for (const id of ['500-550', '550-600', '600-650', '650-700', '700-750']) put(m, IX[id], 37.6 / 5, 0.85, 0, 50);
    const make = (end: number) => vol(distill(m, [525, end], 0.01)[1]);
    let lo = 525, hi = 750; while (hi - lo > 0.01) { const c = (lo + hi) / 2; if (make(c) < 20) lo = c; else hi = c; }
    expect(lo).toBeGreaterThan(657); expect(lo).toBeLessThan(659);
  });
  it('cat cracker matches the published pattern (Leffler table 8-1)', () => {
    const cut = distill(crudeMaterial('light'), [650, 1020], 10)[1], r = lab('fcc', [scaled(cut, 10)], { t: 990 });
    const oil = r.take[0], y = r.outs.map(o => vol(o) / oil), total = y.reduce((a, b) => a + b, 0);
    expect(total).toBeGreaterThan(1.05); expect(total).toBeLessThan(1.18);
    expect(y[1]).toBeGreaterThan(0.5); expect(y[1]).toBeLessThan(0.6);
    expect(props(r.outs[1]).rvp).toBeCloseTo(4.4, 0);
  });
  it('reformer trades yield for octane and fades with age (Leffler table 10-2)', () => {
    const n = scaled(distill(crudeMaterial('light'), [220, 315], 5)[1], 20), y = (oct: number, age = 0) => { const w = lab('reformer', [scaled(n, 1)], { oct }); w.m.age = age; w.m.ins[0].m = scaled(n, 1); const p = unit('reformer').plan!(w.m, 0.01, new World()) as any; return { y: vol(p.outs[2]), o: props(p.outs[2]).octane }; };
    expect(y(96).y).toBeLessThan(y(88).y); expect(y(96).o).toBeGreaterThan(y(88).o);
    expect(y(92, 1).y).toBeLessThan(y(92, 0).y); expect(y(92, 0).o - y(92, 1).o).toBeCloseTo(2, 0);
    expect(props(lab('reformer', [scaled(n, 1)]).outs[2]).rvp).toBeCloseTo(2.8, 0);
  });
});

describe('conservation', () => {
  const sour = distill(crudeMaterial('medium'), [500, 670], 10)[1], c4 = empty();
  for (const [k, v] of [['iC4', 2], ['C4=', 1.5], ['nC4', 1], ['C3', .1]] as const) put(c4, IX[k], v, 0.58, 0, 92.5);
  const naphtha = distill(crudeMaterial('medium'), [220, 315], 10)[1], vgo = distill(crudeMaterial('heavy'), [650, 1020], 10)[1];
  const cases: [string, ReturnType<typeof empty>[]][] = [['cdu', [scaled(crudeMaterial('heavy'), 9)]], ['reformer', [scaled(naphtha, 20)]], ['hydrotreater', [scaled(sour, 20), h2()]], ['vacuum', [scaled(vgo, 20)]], ['fcc', [scaled(vgo, 20)]], ['alky', [c4]], ['gasplant', [scaled(c4, 1)]]];
  it.each(cases)('%s neither makes nor loses mass', (type, feeds) => { const r = lab(type, feeds); expect(r.made + (r.lost ?? 0)).toBeCloseTo(r.fed, 6); for (const o of r.outs) for (const x of o) expect(x).toBeGreaterThanOrEqual(-1e-9); });
  it('hydrotreating reaches road diesel sulfur at high severity only', () => {
    expect(props(lab('hydrotreater', [scaled(sour, 20), h2()], { sev: 70 }).outs[1]).sulfurPpm).toBeLessThan(15);
    expect(props(lab('hydrotreater', [scaled(sour, 20), h2()], { sev: 20 }).outs[1]).sulfurPpm).toBeGreaterThan(15);
  });
  it('a whole plant balances over ten days', () => {
    const { w } = simple(); run(w, 10);
    const bought = Object.entries(w.stats.crude).reduce((a, [k, v]) => a + v * mass(crudeMaterial(k)), 0);
    expect(w.heldMass() + w.stats.lostMass).toBeCloseTo(bought, 4);
  });
});

describe('economics follow the book (Leffler tables 20-2 to 20-4)', () => {
  const daily = (f: typeof simple, crude: string) => { const { w } = f(crude); w.cash = 1e5; run(w, 6); const d = w.days.slice(3); return d.reduce((a, x) => a + w.operating(x), 0) / d.length; };
  it('a topping plant profits on light crude and loses on heavy', () => { expect(daily(topping, 'light')).toBeGreaterThan(0); expect(daily(topping, 'heavy')).toBeLessThan(0); }, 20000);
  it('a complex refinery prefers heavy crude to light', () => { expect(daily(complex, 'heavy')).toBeGreaterThan(daily(complex, 'light')); }, 20000);
  it('conversion units beat a topping plant', () => { expect(daily(complex, 'medium')).toBeGreaterThan(daily(topping, 'light')); }, 20000);
});

describe('plant behaviour', () => {
  it('overflow pipes open only when the main route is full', () => {
    const { w, m } = simple(); const naphtha = w.links.find(l => l.b === m.n.id)!; naphtha.overflow = true; run(w, 4);
    expect(m.b.inFlow[1]).toBeGreaterThan(0.5); expect(naphtha.flow).toBeGreaterThan(0.5);
  });
  it('stops the crude unit when an output has nowhere to go', () => {
    const { w, m } = topping(); const l = w.links.find(l => l.a === m.c.id && l.ap === 5)!; run(w, 2); expect(m.c.util).toBeGreaterThan(0.8);
    w.unlink(l); run(w, 1); expect(m.c.util).toBeLessThan(0.05); expect(m.c.text).toContain('Residue');
  });
  it('sends gas to a flare only when it is backed up', () => {
    const { w, m } = simple(); run(w, 4); expect(m.fl.inFlow[0]).toBeGreaterThan(0);
    expect(m.h.inFlow[1]).toBeGreaterThan(0);
  });
  it('raising a cut point makes both neighbours heavier', () => {
    const a = distill(crudeMaterial('medium'), [220, 315, 500], 10), b = distill(crudeMaterial('medium'), [220, 330, 500], 10);
    expect(props(b[1]).sg).toBeGreaterThan(props(a[1]).sg); expect(props(b[2]).sg).toBeGreaterThan(props(a[2]).sg);
  });
  it('same seed gives the same result, through a save and load', () => {
    const a = simple().w, b = simple().w; run(a, 3); run(b, 3); expect(a.cash).toBe(b.cash);
    const c = World.load(a.save()); run(a, 3); run(c, 3); expect(c.cash).toBeCloseTo(a.cash, 6);
  });
  it('crude curves add up', () => { for (const id of ['light', 'medium', 'heavy']) { const m = crudeMaterial(id); expect(vol(m)).toBeCloseTo(1, 3); let l = 0; for (let i = 0; i < FIRST_LIQUID; i++) l += m[V + i]; expect(l).toBeLessThan(0.05); } });
});
void add;
