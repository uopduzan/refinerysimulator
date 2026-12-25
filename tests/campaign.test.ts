import { expect, it } from 'vitest';
import { GOALS } from '../src/sim/goals';
import { assemble } from '../src/sim/scenarios';
import { unit } from '../src/sim/units';
import { Machine, World } from '../src/sim/world';
import { suggest } from '../src/ui/ui';

/** Plays the campaign with the real starting cash and locks, the way a careful player would. */
it('the first five goals can be reached from the starting cash', () => {
  const w = new World(7), m: Record<string, Machine> = {}, log: string[] = [];
  const until = (what: string, done: () => boolean, days: number) => {
    const t0 = w.day;
    while (!done()) {
      w.step();
      if (w.day - t0 > days) throw new Error(`${what}: not reached in ${days} days. Cash ${w.cash.toFixed(0)}, rate ${w.rate.toFixed(0)}.\n${log.join('\n')}\n${w.machines.map(x => `${x.type}: ${x.text}`).join('\n')}`);
    }
    log.push(`${what}: day ${w.day.toFixed(1)}, cash ${w.cash.toFixed(0)}, rate ${w.rate.toFixed(0)}`);
  };
  type Units = Parameters<typeof assemble>[1]; type Pipes = Parameters<typeof assemble>[2];
  const buy = (name: string, units: Units, pipes: Pipes) => {
    const cost = Object.values(units).reduce((a, u) => a + unit(u[0]).cost, 0) + 300;
    until(`afford ${name} ($${cost}k)`, () => w.cash >= cost, 30); assemble(w, units, pipes, m);
  };
  const cut = (a: string, ap: number, b: string) => w.unlink(w.links.find(l => l.a === m[a].id && l.ap === ap && l.b === m[b].id)!);
  const goal = (n: number, days: number) => until(GOALS[n].title, () => w.goal > n, days);

  buy('topping plant', { t: ['terminal', 4, 28, { crude: 'light' }], c: ['cdu', 11, 26], n: ['dock', 23, 21], j: ['dock', 39, 28], dd: ['dock', 39, 35], a: ['dock', 33, 50], fl: ['flare', 42, 3] },
    [['t', 0, 'c', 0], ['c', 0, 'fl', 0], ['c', 1, 'n', 0], ['c', 2, 'n', 0], ['c', 3, 'j', 0], ['c', 4, 'dd', 0], ['c', 5, 'a', 0]]);
  goal(0, 3); goal(1, 8);
  buy('reformer', { r: ['reformer', 34, 13, { oct: 95, auto: true }], b: ['blender', 76, 22, { r0: 90, r1: 10 }], g: ['dock', 86, 22] }, []);
  cut('c', 2, 'n');
  assemble(w, {}, [['c', 2, 'r', 0], ['r', 0, 'fl', 0], ['r', 1, 'fl', 0], ['r', 2, 'b', 0], ['c', 1, 'b', 1], ['b', 0, 'g', 0]], m);
  goal(2, 15);
  buy('hydrotreater', { h: ['hydrotreater', 25, 34, { sev: 70 }], s: ['sulfur', 49, 6], fg: ['dock', 72, 2] }, []);
  cut('c', 4, 'dd');
  assemble(w, {}, [['c', 4, 'h', 0], ['r', 0, 'h', 1], ['h', 1, 'dd', 0], ['h', 0, 's', 0], ['s', 0, 'fg', 0]], m);
  goal(3, 15);
  buy('cracker', { v: ['vacuum', 21, 44], fc: ['fcc', 46, 41], lc: ['dock', 60, 42], sl: ['dock', 60, 47], ov: ['dock', 68, 34] }, []);
  cut('c', 5, 'a');
  assemble(w, {}, [['c', 5, 'v', 0], ['v', 1, 'a', 0], ['v', 0, 'fc', 0], ['fc', 0, 's', 0], ['fc', 1, 'b', 2], ['fc', 1, 'ov', 0], ['fc', 2, 'lc', 0], ['fc', 3, 'sl', 0]], m);
  w.links.find(l => l.b === m.ov.id)!.overflow = true;
  until('cracker running', () => m.b.inFlow[2] > 0.05, 5); for (let i = 0; i < 60; i++) w.step();
  expect(suggest(w, m.b)).toBe(true);
  goal(4, 20);
  if (process.env.REPORT) console.log(log.join('\n'));
  expect(w.day).toBeLessThan(45);
}, 60000);
