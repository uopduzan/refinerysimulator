import { describe, expect, it } from 'vitest';
import { Command, apply } from '../src/sim/commands';
import { ignite } from '../src/sim/disaster';
import { simple, topping } from '../src/sim/scenarios';
import { TICKS_PER_DAY, World, buildDays } from '../src/sim/world';
const run = (w: World, days: number) => { for (let i = 0; i < days * TICKS_PER_DAY; i++) w.step(); };

describe('construction', () => {
  it('a unit does nothing until it is built, then starts', () => {
    const { w, m } = topping(); m.c.built = 0; run(w, buildDays('cdu') - 0.05); expect(m.c.util).toBe(0); expect(m.c.text).toContain('Under construction');
    run(w, 0.6); expect(m.c.built).toBe(1); expect(m.c.util).toBeGreaterThan(0.2);
  });
  it('progress survives saving', () => { const w = new World(); w.build('cdu', 10, 10); run(w, 0.5); const b = w.machines[0].built; expect(b).toBeGreaterThan(0.2); expect(World.load(w.save()).machines[0].built).toBe(b); });
});
describe('incidents', () => {
  it('a leak loses product and money until it is fixed', () => {
    const lost = (leak: boolean) => { const { w, m } = simple(); run(w, 2); const l = w.links.find(l => l.a === m.c.id && l.ap === 4)!, before = w.stats.lostMass; if (leak) w.strike(l, 'leak'); const cash = w.cash; run(w, 1); return { w, money: w.cash - cash, mass: w.stats.lostMass - before }; };
    const a = lost(false), b = lost(true); expect(b.money).toBeLessThan(a.money - 30);
    expect(apply(b.w, { do: 'fix', id: b.w.incidents[0].id })).toBe(true); expect(b.w.incidents.length).toBe(0);
  });
  it('a stuck valve chokes its line, and a crew frees it', () => {
    const { w, m } = topping(); run(w, 2); const l = w.links.find(l => l.b === m.c.id)!, was = l.flow, i = w.strike(l, 'valve'); run(w, 0.3); expect(l.flow).toBeLessThan(was * 0.4);
    expect(apply(w, { do: 'crew', id: i.id })).toBe(true); run(w, 1); expect(w.incidents.length).toBe(0); expect(l.flow).toBeGreaterThan(was * 0.9);
  });
  it('trouble comes at a bearable rate', () => { const { w } = simple(); w.hazards = true; w.cash = 1e5; let n = 0; for (let d = 0; d < 30; d++) { run(w, 1); n += w.incidents.length; w.incidents = []; } expect(n).toBeGreaterThan(5); expect(n).toBeLessThan(20); }, 20000);
});
it('co-op groundwork: two copies of the world stay identical when they receive the same commands', () => {
  const a = new World(5), b = new World(5), send = (c: Command) => { const x = apply(a, JSON.parse(JSON.stringify(c))), y = apply(b, JSON.parse(JSON.stringify(c))); expect(typeof x).toBe(typeof y); return x as any; };
  for (const w of [a, b]) w.hazards = true;
  const t = send({ do: 'build', type: 'terminal', x: 16, y: 25, rot: 0 }), c = send({ do: 'build', type: 'cdu', x: 23, y: 23, rot: 0 }), f = send({ do: 'build', type: 'flare', x: 34, y: 9, rot: 0 });
  send({ do: 'connect', a: t.id, ap: 0, b: c.id, bp: 0 }); send({ do: 'connect', a: c.id, ap: 0, b: f.id, bp: 0 });
  for (let i = 1; i < 6; i++) { const d = send({ do: 'build', type: 'dock', x: 40, y: 8 + i * 5, rot: 0 }); send({ do: 'connect', a: c.id, ap: i, b: d.id, bp: 0 }); }
  run(a, 2); run(b, 2); send({ do: 'set', id: c.id, key: 'c3', value: 520 }); run(a, 4); run(b, 4);
  expect(a.day).toBeGreaterThan(5); expect(a.stats.sold.jet).toBeGreaterThan(1); expect(a.save()).toBe(b.save()); expect(apply(a, { do: 'remove', id: 9999 })).toContain('no longer');
});
describe('trouble on units, and fires', () => {
  it('a tripped feed pump and dead burners slow the unit until someone fixes them', () => {
    for (const kind of ['pump', 'furnace'] as const) { const { w, m } = topping(); run(w, 3); const was = m.c.util, i = w.trip(m.c, kind); run(w, 1); expect(m.c.util).toBeLessThan(was * 0.6); apply(w, { do: 'fix', id: i.id }); run(w, 1.5); expect(m.c.util).toBeGreaterThan(was * 0.85); }
  });
  it('a forgotten leak catches fire once, burns off product, and water puts it out', () => {
    const { w, m } = simple(); run(w, 2); w.sandbox = w.hazards = true; const l = w.links.find(l => l.a === m.c.id && l.path.length > 3)!, i = w.strike(l, 'leak'); for (let d = 0; d < 8 && !w.disasters.length; d += 0.1) run(w, 0.1);
    expect(w.disasters.length).toBe(1); expect(w.incidents).not.toContain(i); const lost = w.stats.lostMass; run(w, 0.2); expect(w.stats.lostMass).toBeGreaterThan(lost); const id = w.disasters[0].id;
    apply(w, { do: 'hose', id, on: true }); run(w, 0.5); expect(w.disasters.some(d => d.id === id)).toBe(false);
  });
  it('a drill changes nothing in the plant', () => {
    const money = (drill: boolean) => { const { w } = simple(); run(w, 2); if (drill) { expect(apply(w, { do: 'drill', kind: 'fire' })).toBe(true); expect(typeof apply(w, { do: 'drill', kind: 'pump' })).toBe('string'); } const c = w.cash; run(w, 1); return w.cash - c; };
    expect(money(true)).toBeCloseTo(money(false), 6);
  });
  it('a practice fire never spreads or explodes, its crew is free, and water ends it', () => {
    const { w } = simple(); run(w, 2); apply(w, { do: 'drill', kind: 'fire' }); const d = w.disasters[0], flow = w.links.find(l => l.id === d.link)!.flow; run(w, 3); expect(w.blasts.length).toBe(0); expect(w.disasters).toEqual([d]); expect(w.machines.every(m => m.damage === 0 && m.strain === 0)).toBe(true); expect(w.links.find(l => l.id === d.link)!.flow).toBeGreaterThan(flow * 0.8);
    w.cash = 0; expect(apply(w, { do: 'firecrew', id: d.id })).toBe(true); run(w, 1); expect(w.disasters.length).toBe(0);
  });
  it('a unit that burns has no burners left to relight, and an old save with a pipe fire still loads', () => {
    const { w, m } = topping(); run(w, 1); w.trip(m.c, 'furnace'); ignite(w, m.c); expect(w.incidents.length).toBe(0);
    const s = simple().w; run(s, 1); const i = s.strike(s.links.find(l => l.path.length > 3)!, 'leak'), old = JSON.parse(s.save()); Object.assign(old.incidents[0], { kind: 'fire', heat: 0.6 }); const b = World.load(JSON.stringify(old)); expect(b.incidents.length).toBe(0); expect(b.disasters[0]).toMatchObject({ kind: 'jet', link: i.link, cell: i.cell }); run(b, 0.1);
  });
  it('removing a unit clears its trouble, and trouble survives saving', () => { const { w, m } = topping(); run(w, 1); w.trip(m.c, 'pump'); expect(World.load(w.save()).incidents[0].machine).toBe(m.c.id); w.remove(m.c); expect(w.incidents.length).toBe(0); run(w, 0.1); });
});
