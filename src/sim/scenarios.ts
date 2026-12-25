import { Machine, World } from './world';

type At = [string, number, number, Record<string, number | string | boolean>?];
/** Builds a whole plant from a list. Used by the tests and by the "example refinery" menu. */
export function assemble(w: World, units: Record<string, At>, pipes: [string, number, string, number][], m: Record<string, Machine> = {}) {
  for (const [k, [type, x, y, set]] of Object.entries(units)) { const r = w.build(type, x, y); if (typeof r === 'string') throw new Error(`${k}: ${r}`); Object.assign(r.set, set); if (set?.product) r.set.auto = false; m[k] = r; }
  for (const [a, ap, b, bp] of pipes) {
    const pa = w.portsAt(m[a]).find(p => p.out && p.index === ap)!, pb = w.portsAt(m[b]).find(p => !p.out && p.index === bp)!, r = w.connect(pa, pb);
    if (typeof r === 'string') throw new Error(`${a}.${ap} to ${b}.${bp}: ${r}`);
  }
  return m;
}
const sandbox = (cash: number) => { const w = new World(); w.sandbox = w.instant = true; w.cash = 1e6; return { w, done: () => { w.cash = cash; w.today = {}; } }; };

export function topping(crude = 'light') {
  const { w, done } = sandbox(1000);
  const m = assemble(w, {
    t: ['terminal', 6, 21, { crude }], c: ['cdu', 14, 19],
    d0: ['dock', 30, 8, { product: 'lpg' }], d1: ['dock', 30, 13, { product: 'naphtha' }], d3: ['dock', 30, 19, { product: 'jet' }], d4: ['dock', 30, 24, { product: 'heating' }], d5: ['dock', 30, 29, { product: 'fueloil' }],
  }, [['t', 0, 'c', 0], ['c', 0, 'd0', 0], ['c', 1, 'd1', 0], ['c', 2, 'd1', 0], ['c', 3, 'd3', 0], ['c', 4, 'd4', 0], ['c', 5, 'd5', 0]]);
  done(); return { w, m };
}
export function simple(crude = 'light') {
  const { w, done } = sandbox(2000);
  const m = assemble(w, {
    t: ['terminal', 6, 25, { crude }], c: ['cdu', 14, 23],
    r: ['reformer', 27, 13, { oct: 95, auto: true }], b: ['blender', 44, 14, { r0: 80, r1: 20 }], g: ['dock', 56, 14, { product: 'gasoline' }],
    n: ['dock', 44, 21, { product: 'naphtha' }], j: ['dock', 44, 27, { product: 'jet' }],
    h: ['hydrotreater', 27, 31], dd: ['dock', 44, 33, { product: 'diesel' }], f: ['dock', 27, 40, { product: 'fueloil' }],
    s: ['sulfur', 44, 7], gp: ['dock', 56, 7, { product: 'fuelgas' }], fl: ['flare', 35, 4],
  }, [['t', 0, 'c', 0], ['c', 1, 'b', 1], ['c', 1, 'n', 0], ['c', 2, 'r', 0], ['c', 3, 'j', 0], ['c', 4, 'h', 0], ['c', 5, 'f', 0],
    ['r', 2, 'b', 0], ['r', 0, 'h', 1], ['h', 1, 'dd', 0], ['b', 0, 'g', 0], ['c', 0, 's', 0], ['r', 1, 's', 0], ['h', 0, 's', 0], ['s', 0, 'gp', 0], ['r', 0, 'fl', 0]]);
  done(); return { w, m };
}

export function complex(crude = 'medium') {
  const { w, done } = sandbox(4000);
  const m = assemble(w, {
    t: ['terminal', 4, 28, { crude }], c: ['cdu', 11, 26],
    hp: ['h2plant', 13, 15], nh: ['hydrotreater', 23, 13, { sev: 40 }], r: ['reformer', 34, 13, { oct: 95, auto: true }], n: ['dock', 23, 21, { product: 'naphtha' }],
    jh: ['hydrotreater', 25, 27, { sev: 30 }], j: ['dock', 39, 28, { product: 'jet' }],
    h: ['hydrotreater', 25, 34, { sev: 70 }], dd: ['dock', 39, 35, { product: 'diesel' }],
    v: ['vacuum', 21, 44], vh: ['hydrotreater', 33, 42, { sev: 50 }], fc: ['fcc', 46, 41], a: ['dock', 33, 50, { product: 'asphalt' }],
    lc: ['dock', 60, 42, { product: 'heating' }], sl: ['dock', 60, 47, { product: 'asphalt' }],
    s: ['sulfur', 49, 6], s2: ['sulfur', 49, 11], gp: ['gasplant', 60, 7], fg: ['dock', 72, 2, { product: 'fuelgas' }], lp: ['dock', 72, 7, { product: 'lpg' }],
    al: ['alky', 68, 13], bu: ['dock', 82, 13, { product: 'lpg' }],
    b: ['blender', 76, 22, { mix: true }], g: ['dock', 86, 22, { product: 'gasoline' }], fl: ['flare', 42, 3],
  }, [['t', 0, 'c', 0], ['c', 0, 's2', 0], ['c', 1, 'n', 0], ['c', 2, 'nh', 0], ['c', 3, 'jh', 0], ['c', 4, 'h', 0], ['c', 5, 'v', 0],
    ['hp', 0, 'nh', 1], ['hp', 0, 'jh', 1], ['hp', 0, 'h', 1], ['hp', 0, 'vh', 1], ['nh', 1, 'r', 0], ['nh', 0, 's', 0], ['r', 0, 'nh', 1], ['r', 0, 'jh', 1], ['r', 0, 'h', 1], ['r', 0, 'vh', 1], ['r', 0, 'fl', 0], ['r', 1, 's2', 0], ['r', 2, 'b', 1],
    ['jh', 1, 'j', 0], ['h', 1, 'dd', 0], ['jh', 0, 's', 0], ['h', 0, 's', 0], ['v', 0, 'vh', 0], ['v', 1, 'a', 0], ['vh', 1, 'fc', 0], ['vh', 0, 's2', 0],
    ['fc', 0, 's2', 0], ['fc', 1, 'b', 0], ['fc', 2, 'lc', 0], ['fc', 3, 'sl', 0], ['s', 0, 'gp', 0], ['s2', 0, 'gp', 0], ['gp', 0, 'fg', 0], ['gp', 1, 'lp', 0], ['gp', 2, 'al', 0],
    ['al', 0, 'b', 2], ['al', 1, 'bu', 0], ['b', 0, 'g', 0]]);
  done(); return { w, m };
}
