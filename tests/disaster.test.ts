import { describe, expect, it } from 'vitest';
import { apply } from '../src/sim/commands';
import { crudeMaterial } from '../src/sim/data';
import { LEAK_IGNITE, ignite, rupture } from '../src/sim/disaster';
import { scaled, vol } from '../src/sim/material';
import { complex, simple, topping } from '../src/sim/scenarios';
import { Machine, TICKS_PER_DAY, World } from '../src/sim/world';
const run = (w: World, days: number) => { for (let i = 0; i < days * TICKS_PER_DAY; i++) w.step(); }, said = (w: World, t: RegExp) => w.messages.filter(m => t.test(m.text));

describe('fires', () => {
  it('a neglected leak warns first, then burns, and a repaired one never does', () => {
    const go = (fix: boolean) => { const { w, m } = simple(); run(w, 2); w.hazards = true; const l = w.links.find(l => l.a === m.c.id && l.ap === 4)!, i = w.strike(l, 'leak'); run(w, LEAK_IGNITE - 0.1); expect(said(w, /could ignite/).length).toBe(1); expect(w.disasters.length).toBe(0); if (fix) w.fix(i.id); run(w, 0.15); return w; };
    expect(go(false).disasters[0]?.kind).toBe('jet'); expect(go(true).disasters.length).toBe(0);
  });
  it('a unit fire warns, explodes, and leaves damage that must be paid for', () => {
    const { w, m } = simple(); run(w, 1); w.cash = 9000; const d = ignite(w, m.c)!; run(w, 0.2); expect(m.c.text).toBe('On fire'); expect(w.blasts.length).toBe(0);
    run(w, 1.2); expect(said(w, /about to explode/).length).toBe(1); expect(w.blasts.length).toBe(1); expect(m.c.damage).toBe(1); expect(apply(w, { do: 'repair', id: m.c.id })).toContain('fire'); expect(apply(w, { do: 'remove', id: m.c.id })).toContain('fire');
    expect(apply(w, { do: 'firecrew', id: d.id })).toBe(true); run(w, 1); expect(w.disasters.find(x => x.id === d.id)).toBeUndefined(); expect(m.c.util).toBeLessThan(0.01);
    const cash = w.cash; expect(apply(w, { do: 'repair', id: m.c.id })).toBe(true); expect(cash - w.cash).toBeGreaterThan(400); run(w, 1.5); expect(m.c.damage).toBe(0); expect(m.c.util).toBeGreaterThan(0.1);
  });
  it('a prompt crew or a player with water stops it before it explodes', () => {
    for (const how of ['firecrew', 'hose'] as const) { const { w, m } = simple(); run(w, 1); const d = ignite(w, m.c)!; run(w, 0.5); apply(w, how === 'hose' ? { do: how, id: d.id, on: true } : { do: how, id: d.id }); run(w, 0.8); expect(w.disasters.length).toBe(0); expect(w.blasts.length).toBe(0); expect(m.c.damage).toBeLessThan(0.5); }
  });
  it('fire spreads to close neighbors only', () => {
    const w = new World(); w.sandbox = w.instant = true; w.cash = 1e5; const a = w.build('cdu', 20, 20), b = w.build('fcc', 25, 20), c = w.build('vacuum', 45, 20); for (const x of [a, b, c]) if (typeof x === 'string') throw new Error(x);
    ignite(w, a as any); run(w, 2.5); expect((b as any).damage).toBeGreaterThan(0); expect((c as any).damage + (c as any).strain).toBe(0);
  });
  it('a tank fire burns off its contents, and a nearly empty tank cannot boil over', () => {
    const go = (kb: number) => { const w = new World(); w.sandbox = w.instant = true; w.cash = 1e5; const t = w.build('tank', 20, 20) as Machine; t.ins[0].m = t.outs[0].m = scaled(crudeMaterial('medium'), kb); ignite(w, t); run(w, 1.4); return { w, t }; };
    const full = go(120), low = go(8); expect(full.w.blasts[0]?.kind).toBe('boilover'); expect(vol(full.t.ins[0].m)).toBeLessThan(100); expect(low.w.blasts.length).toBe(0); expect(low.w.disasters.length).toBe(0);
  });
});
it('overwork builds stress, warns twice, and backing off cures it', () => {
  const { w, m } = topping(); w.hazards = true; w.incidents = []; run(w, 1); m.c.set.load = 120; let n = 0; while (!said(w, /close to failing/).length && n++ < 9) { run(w, 0.5); w.incidents = []; } expect(said(w, /under stress/).length).toBe(1); expect(w.disasters.length).toBe(0);
  m.c.set.load = 100; run(w, 2); expect(m.c.strain).toBe(0); expect(w.disasters.length).toBe(0);
});
it('sour gas leaks become a toxic cloud, not a jet fire', () => {
  const { w, m } = complex(); run(w, 2); const l = w.links.find(l => l.b === m.s.id)!; expect(rupture(w, l)!.kind).toBe('gas'); const f = w.today.fines ?? 0; run(w, 0.3); expect(w.today.fines ?? 0).toBeLessThan(f);
});
it('a burning plant survives saving, and copies stay identical', () => {
  const mk = () => { const { w, m } = complex(); w.hazards = true; run(w, 1); ignite(w, m.fc); run(w, 0.6); return w; }, a = mk(), b = World.load(a.save()); run(a, 2); run(b, 2); expect(a.blasts.length).toBeGreaterThan(0); expect(b.save()).toBe(a.save());
});
it('old saves without disasters still open', () => { const { w } = simple(), d = JSON.parse(w.save()); delete d.disasters; delete d.blasts; delete d.surge; for (const m of d.machines) { delete m.strain; delete m.damage; delete m.mend; } const o = World.load(JSON.stringify(d)); run(o, 0.2); expect(o.disasters).toEqual([]); expect(o.machines[0].strain).toBe(0); });
