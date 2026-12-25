import { CRUDES, PRODUCTS, passes, productById, crudeMaterial } from './data';
import { FIRST_LIQUID, IX, M, Material, N, Q, S, SLICES, V, distill, empty, fracBelow, mass, mid, moveSlice, props, put, scaled, sulfur, vol } from './material';
import type { Machine, World } from './world';

export interface PortDef { name: string; x: number; y: number; dx: number; dy: number; gas?: boolean }
export interface Control { key: string; label: string; min: number; max: number; step: number; def: number; unit: string; help: string }
export interface Plan { take: number[]; outs: Material[]; lost?: number; commit?: (share: number) => void; note?: string; short?: boolean }
export interface UnitDef {
  type: string; name: string; blurb: string; w: number; h: number; cost: number; cap: number; fixed: number; perKb: number;
  ins: PortDef[]; outs: PortDef[]; controls: Control[];
  /** Work out one step. A string means the unit is idle, and says why. */
  plan?: (m: Machine, dt: number, w: World) => Plan | string;
}
const L = (name: string, y: number): PortDef => ({ name, x: -1, y, dx: -1, dy: 0 });
const R = (name: string, w: number, y: number, gas = false): PortDef => ({ name, x: w, y, dx: 1, dy: 0, gas });
const load: Control = { key: 'load', label: 'Throughput', min: 30, max: 120, step: 5, def: 100, unit: '%', help: 'Above 100% the unit makes more but separates or reacts less well. Above 110% it wears, and can catch fire.' };
const part = (m: Material, v: number) => { const t = vol(m); return t > 0 ? scaled(m, v / t) : empty(); };
const share = (have: number, want: number) => Math.min(1, have / want) < 0.98;

/** Spread a product over slices. `bins` are [slice, share of volume]. */
function spread(out: Material, bins: [string, number][], massAmt: number, sg: number, sMass: number, q: number) {
  const v = massAmt / sg;
  for (const [id, f] of bins) put(out, IX[id], v * f, sg, massAmt > 0 ? sMass / massAmt : 0, q);
}
const REFORMATE: [string, number][] = [['90-160', .06], ['160-220', .18], ['220-260', .3], ['260-315', .3], ['315-350', .12], ['350-400', .04]];
const CATGAS: [string, number][] = [['90-160', .13], ['160-220', .26], ['220-260', .18], ['260-315', .2], ['315-350', .13], ['350-400', .1]];
const ALKYLATE: [string, number][] = [['90-160', .15], ['160-220', .28], ['220-260', .37], ['260-315', .12], ['315-350', .08]];
const LCO: [string, number][] = [['400-450', .2], ['450-500', .2], ['500-550', .2], ['550-600', .2], ['600-650', .15], ['650-700', .05]];
const SLURRY: [string, number][] = [['700-750', .25], ['750-800', .25], ['800-900', .3], ['900-1000', .2]];
const gases = (out: Material, list: [string, number][], massAmt: number) => { for (const [id, f] of list) put(out, IX[id], (massAmt * f) / SLICES[IX[id]].sg, SLICES[IX[id]].sg, 0, 92.5); };
const h2s = (out: Material, sMass: number) => { const m = sMass * 34 / 32; out[V + IX.H2S] += m / 0.79; out[M + IX.H2S] += m; out[S + IX.H2S] += sMass; };

export const UNITS: UnitDef[] = [
  {
    type: 'terminal', name: 'Crude terminal', blurb: 'Buys crude oil by pipeline. You pay for what flows.', w: 3, h: 3, cost: 200, cap: 60, fixed: 4, perKb: 0,
    ins: [], outs: [R('Crude oil', 3, 1)],
    controls: [{ key: 'load', label: 'Purchase limit', min: 5, max: 60, step: 5, def: 60, unit: ' kb/d', help: 'The most crude to buy each day.' }],
    plan: (m, dt, w) => {
      const id = String(m.set.crude), v = Number(m.set.load) * dt, price = w.crudePrice[id];
      if (w.cash < -w.creditLimit) return 'Credit limit reached: no cash to buy crude';
      return { take: [], outs: [scaled(crudeMaterial(id), v)], commit: s => { w.book('crude', -v * s * price); w.stats.crude[id] = (w.stats.crude[id] ?? 0) + v * s; } };
    },
  },
  {
    type: 'cdu', name: 'Crude unit', blurb: 'Boils crude and separates it by boiling temperature. Every refinery starts here.', w: 4, h: 6, cost: 1500, cap: 40, fixed: 18, perKb: 0.8,
    ins: [L('Crude oil', 3)],
    outs: [R('Gas', 4, 0, true), R('Light naphtha', 4, 1), R('Naphtha', 4, 2), R('Kerosene', 4, 3), R('Diesel', 4, 4), R('Residue', 4, 5)],
    controls: [load,
      { key: 'c1', label: 'Light naphtha | naphtha', min: 160, max: 250, step: 5, def: 220, unit: '°F', help: 'Naphtha below about 160°F cannot be reformed.' },
      { key: 'c2', label: 'Naphtha | kerosene', min: 270, max: 390, step: 5, def: 315, unit: '°F', help: 'Lower it for more jet fuel, raise it for more reformer feed.' },
      { key: 'c3', label: 'Kerosene | diesel', min: 430, max: 560, step: 5, def: 500, unit: '°F', help: 'Raise it for more jet fuel until the jet gets too heavy.' },
      { key: 'c4', label: 'Diesel | residue', min: 580, max: 760, step: 5, def: 670, unit: '°F', help: 'Raise it for more diesel until the diesel gets too heavy.' }],
    plan: (m, dt) => {
      const ld = Number(m.set.load) / 100, want = 40 * ld * dt, v = Math.min(want, vol(m.ins[0].m));
      if (v < want * 0.02) return 'Waiting for crude oil';
      const w = 9 + Math.max(0, ld - 1) * 110, c = [80, ...['c1', 'c2', 'c3', 'c4'].map(k => Number(m.set[k]))];
      return { take: [v], outs: distill(part(m.ins[0].m, v), c, w), short: share(v, want) };
    },
  },
  {
    type: 'dock', name: 'Sales dock', blurb: 'Sells whatever arrives, if it meets the product specification.', w: 3, h: 3, cost: 80, cap: 60, fixed: 2, perKb: 0.1,
    ins: [L('Product', 1)], outs: [], controls: [],
    plan: (m, dt, w) => {
      const b = m.ins[0].m, have = vol(b);
      if (have < 1e-4) return 'Waiting for product';
      if (!m.set.product && have < 1) return 'Sampling the first delivery';
      if (!m.set.product || (m.set.auto && w.tick % 25 === 0)) {
        const now = productById(String(m.set.product)), good = PRODUCTS.filter(p => passes(p, b)).sort((x, y) => w.netPrice(y.id) - w.netPrice(x.id))[0], holds = now && passes(now, b);
        // Change grade when the current one fails, or when a clearly better one is open.
        if (!now || (!holds && good) || (holds && good && w.netPrice(good.id) > w.netPrice(now.id) + 3)) {
          const id = good ? good.id : 'slop';
          if (id !== m.set.product) {
            const why = now && !holds ? now.check(b).find(s => !s.ok) : undefined;
            w.say(!good ? 'Lab: a dock is receiving something no buyer wants. It will sell as slop.' : why ? `Lab: ${now!.name} went off spec (${why.label.toLowerCase()} ${why.have}, ${why.need}). Selling it as ${good.name}.` : `Lab: sample passed. A dock is now selling ${good.name}.`, !good || why ? 'warn' : 'info');
            m.set.product = id;
          }
        }
      }
      const p = productById(String(m.set.product)), v = Math.min(60 * dt, have), fails = p ? p.check(b).filter(s => !s.ok) : [];
      if (p && fails.length && m.set.hold) return `Holding: off spec on ${fails[0].label.toLowerCase()}`;
      const ok = !!p && !fails.length, price = ok ? w.netPrice(p!.id) : w.slopPrice(b);
      return {
        take: [v], outs: [], lost: mass(b) * v / have, short: false,
        note: p && !ok ? `Off spec, selling as slop: ${fails.map(f => `${f.label} ${f.have} (${f.need})`).join(', ')}` : p ? undefined : 'Selling as slop',
        commit: () => w.sell(ok ? p!.id : 'slop', v, price),
      };
    },
  },
  {
    type: 'tank', name: 'Tank', blurb: 'Stores 150 thousand barrels. Mixes everything you send to it.', w: 3, h: 3, cost: 150, cap: 150, fixed: 1, perKb: 0,
    ins: [L('In', 1)], outs: [R('Out', 3, 1)], controls: [],
  },
  {
    type: 'flare', name: 'Flare', blurb: 'Burns gas that has nowhere else to go. Keeps units running, but you pay fines.', w: 2, h: 2, cost: 60, cap: 30, fixed: 1, perKb: 0,
    ins: [{ ...L('Gas', 1), gas: true }], outs: [], controls: [],
    plan: (m, dt, w) => {
      const b = m.ins[0].m, have = vol(b);
      if (have < 0.0005) return 'Standing by';
      const v = Math.min(have, 30 * dt), k = v / have;
      return { take: [v], outs: [], lost: mass(b) * k, note: 'Burning gas: lost income and fines', commit: () => { w.book('fines', -(v * 6 + sulfur(b) * k * 900)); w.stats.flared += v; } };
    },
  },
  {
    type: 'reformer', name: 'Reformer', blurb: 'Turns low-octane naphtha into high-octane gasoline, and makes hydrogen.', w: 5, h: 4, cost: 1200, cap: 10, fixed: 14, perKb: 2.5,
    ins: [L('Naphtha', 1)], outs: [R('Hydrogen', 5, 0, true), R('Gas', 5, 1, true), R('Reformate', 5, 3)],
    controls: [{ ...load, max: 100 }, { key: 'oct', label: 'Target octane', min: 84, max: 97, step: 1, def: 92, unit: '', help: 'More octane means less product and faster catalyst wear.' }],
    plan: (m, dt, w) => {
      if (m.set.auto && m.age >= 1 && !m.offline) w.regenerate(m);
      if (m.offline > 0) return `Regenerating catalyst: ${(m.offline * 24).toFixed(0)} h left`;
      const want = 10 * Number(m.set.load) / 100 * dt, have = vol(m.ins[0].m), v = Math.min(want, have);
      if (v < want * 0.02) return 'Waiting for naphtha';
      const f = part(m.ins[0].m, v), ref = empty(), gas = empty(), hyd = empty();
      let mr = 0, heavy = 0;
      for (let i = 0; i < N; i++) {
        const s = SLICES[i];
        if (i < FIRST_LIQUID) moveSlice(f, i, 1, i === IX.H2 ? hyd : gas);
        else if (s.lo >= 160 && s.hi <= 400) mr += f[M + i];
        else { moveSlice(f, i, 1, ref); if (s.lo >= 400) heavy += f[V + i]; }
      }
      const age = m.age, o = Number(m.set.oct), got = o - 2 * age - 6 * Math.max(0, age - 1), d = o - 89;
      const y = 0.88 - 0.006 * d - 0.0008 * Math.max(0, d) ** 2 - 0.04 * Math.min(2, age), yh = 0.02 * (1 + 0.04 * d);
      let sIn = 0; for (let i = FIRST_LIQUID; i < N; i++) if (SLICES[i].lo >= 160 && SLICES[i].hi <= 400) sIn += f[S + i];
      const sGas = sIn * 34 / 32;
      spread(ref, REFORMATE, mr * y, 0.79, 0, got);
      put(hyd, IX.H2, mr * yh / 0.07, 0.07, 0, 92.5);
      h2s(gas, sIn);
      gases(gas, [['C1C2', .22], ['C3', .23], ['iC4', .27], ['nC4', .28]], Math.max(0, mr * (1 - y - yh) - sGas));
      const p = props(f), rate = 0.035 * Math.exp(d * 0.11) * (1 + p.sulfurPpm / 200) * (1 + 12 * heavy / v);
      return {
        take: [v], outs: [hyd, gas, ref], short: share(v, want),
        note: heavy / v > 0.1 ? 'Feed is too heavy: catalyst is coking fast' : age > 1 ? 'Catalyst is spent: regenerate it' : p.sulfurPpm > 400 ? 'Sulfur in the feed is wearing out the catalyst' : undefined,
        commit: s => { m.age += rate * dt * s * v / want; if (age < 1 && m.age >= 1) w.say('Reformer catalyst is spent. Regenerate it to recover octane and yield.', 'warn'); },
      };
    },
  },
  {
    type: 'blender', name: 'Blender', blurb: 'Mixes up to four streams in the proportions you set.', w: 3, h: 4, cost: 250, cap: 40, fixed: 4, perKb: 0.3,
    ins: [L('Component A', 0), L('Component B', 1), L('Component C', 2), L('Component D', 3)], outs: [R('Blend', 3, 1)],
    controls: ['A', 'B', 'C', 'D'].map((n, i) => ({ key: `r${i}`, label: `Component ${n}`, min: 0, max: 100, step: 1, def: i < 2 ? 50 : 0, unit: ' parts', help: '' })),
    plan: (m, dt) => {
      // Either follow the recipe, or use every component at the rate it arrives.
      const r = [0, 1, 2, 3].map(i => (m.set.mix ? vol(m.ins[i].m) : Number(m.set[`r${i}`]))), t = r.reduce((a, b) => a + b, 0);
      if (m.set.mix && t < 1e-3) return 'Waiting for components';
      if (!t) return 'Set the blend proportions';
      let v = 40 * dt, who = -1;
      r.forEach((x, i) => { if (x > 0) { const lim = vol(m.ins[i].m) / (x / t); if (lim < v) { v = lim; who = i; } } });
      const idle = r.findIndex((x, i) => x === 0 && vol(m.ins[i].m) > m.ins[i].cap * 0.9);
      const stuck = idle >= 0 && !m.set.mix ? `Component ${'ABCD'[idle]} is full, but the recipe uses none of it` : undefined;
      if (v < 40 * dt * 0.01) return stuck ?? (who < 0 || m.set.mix ? 'Waiting for components' : `Waiting for component ${'ABCD'[who]}`);
      const out = empty();
      r.forEach((x, i) => { if (x > 0) { const f = part(m.ins[i].m, v * x / t); for (let j = 0; j < out.length; j++) out[j] += f[j]; } });
      return { take: r.map(x => v * x / t), outs: [out], short: false, note: stuck };
    },
  },
  {
    type: 'hydrotreater', name: 'Hydrotreater', blurb: 'Uses hydrogen to strip sulfur out of any liquid stream.', w: 4, h: 4, cost: 700, cap: 14, fixed: 8, perKb: 1.2,
    ins: [L('Oil', 1), { ...L('Hydrogen', 3), gas: true }], outs: [R('Sour gas', 4, 0, true), R('Clean oil', 4, 2)],
    controls: [{ ...load, max: 100 }, { key: 'sev', label: 'Severity', min: 10, max: 100, step: 5, def: 65, unit: '%', help: 'Removes more sulfur but uses more hydrogen, and costs gasoline some octane.' }],
    plan: (m, dt) => {
      const want = 14 * Number(m.set.load) / 100 * dt, sev = Number(m.set.sev) / 100, feed = m.ins[0].m, have = vol(feed);
      let v = Math.min(want, have);
      if (v < want * 0.02) return 'Waiting for oil';
      const need = (f: Material) => mass(f) * (0.0025 + 0.004 * sev) + sulfur(f) * 0.19;
      const h2v = m.ins[1].m, h2Vol = vol(h2v), h2Mass = h2v[M + IX.H2], one = part(feed, v), n1 = need(one);
      let lack = false;
      if (h2Mass < n1) { v *= h2Mass / n1; lack = true; }
      if (v < want * 0.02) return 'Waiting for hydrogen';
      const f = part(feed, v), n = need(f), hGas = part(h2v, h2Vol * n / h2Mass), oil = empty(), gas = empty();
      let sRem = 0;
      for (let i = 0; i < N; i++) {
        if (i < FIRST_LIQUID) { moveSlice(f, i, 1, gas); continue; }
        const t = mid(i), k = (4 + 6 * sev) * (1 - 0.25 * Math.max(0, t - 400) / 600), out = f[S + i] * (1 - Math.exp(-k));
        const q = f[V + i] > 0 ? f[Q + i] / f[V + i] : 0, dq = SLICES[i].hi <= 400 ? (q > 72 ? -5 * sev : 0) : 4 * sev;
        oil[V + i] += f[V + i]; oil[M + i] += f[M + i] - out; oil[S + i] += f[S + i] - out; oil[Q + i] += f[V + i] * (q + dq); sRem += out;
      }
      for (let i = 1; i < FIRST_LIQUID; i++) moveSlice(hGas, i, 1, gas);
      const hs = sRem * 34 / 32; h2s(gas, sRem);
      gases(gas, [['C1C2', .5], ['C3', .3], ['nC4', .2]], Math.max(0, hGas[M + IX.H2] - (hs - sRem)));
      return { take: [v, vol(hGas)], outs: [gas, oil], short: share(v, want) && !lack, note: lack ? 'Short of hydrogen' : undefined };
    },
  },
  {
    type: 'h2plant', name: 'Hydrogen plant', blurb: 'Makes hydrogen from bought natural gas. Needed to start hydrotreaters that feed a reformer.', w: 3, h: 3, cost: 600, cap: 3, fixed: 5, perKb: 0,
    ins: [], outs: [R('Hydrogen', 3, 1, true)],
    controls: [{ key: 'load', label: 'Limit', min: 0.5, max: 3, step: 0.25, def: 3, unit: ' kb/d', help: 'Costs $28k for each kb. Reformer hydrogen is free, so use that first.' }],
    plan: (m, dt, w) => {
      const v = Number(m.set.load) * dt, out = empty(); put(out, IX.H2, v, 0.07, 0, 92.5);
      return { take: [], outs: [out], commit: s => { w.book('opex', -v * s * 28); w.stats.madeMass += v * s * 0.07; } };
    },
  },
  {
    type: 'sulfur', name: 'Sulfur plant', blurb: 'Cleans hydrogen sulfide out of sour gas and sells the sulfur.', w: 3, h: 3, cost: 400, cap: 12, fixed: 5, perKb: 0.8,
    ins: [{ ...L('Sour gas', 1), gas: true }], outs: [R('Sweet gas', 3, 1, true)], controls: [],
    plan: (m, dt, w) => {
      const b = m.ins[0].m, have = vol(b), v = Math.min(12 * dt, have);
      if (v < 1e-5) return 'Waiting for sour gas';
      const f = part(b, v), out = scaled(f, 1), s = f[S + IX.H2S], hm = f[M + IX.H2S];
      for (const o of [V, M, S, Q]) out[o + IX.H2S] = 0;
      return { take: [v], outs: [out], lost: hm, commit: k => { w.book('sales', s * 0.95 * k * 25); w.book('fines', -s * 0.05 * k * 900); w.stats.sulfur += s * 0.95 * k; } };
    },
  },
  {
    type: 'gasplant', name: 'Gas plant', blurb: 'Separates mixed gas into fuel gas, propane, and butanes.', w: 3, h: 4, cost: 450, cap: 15, fixed: 6, perKb: 1,
    ins: [{ ...L('Mixed gas', 1), gas: true }], outs: [R('Fuel gas', 3, 0, true), R('Propane', 3, 1, true), R('Butanes', 3, 2, true)], controls: [],
    plan: (m, dt) => {
      const want = 15 * dt, v = Math.min(want, vol(m.ins[0].m));
      if (v < want * 0.005) return 'Waiting for gas';
      const f = part(m.ins[0].m, v), o = [empty(), empty(), empty()];
      for (let i = 0; i < N; i++) {
        const k = SLICES[i].id, home = ['H2', 'H2S', 'C1C2'].includes(k) ? 0 : k.startsWith('C3') ? 1 : 2;
        for (let j = 0; j < 3; j++) moveSlice(f, i, j === home ? 0.97 : Math.abs(j - home) === 1 ? (home === 1 ? 0.015 : 0.03) : 0, o[j]);
      }
      return { take: [v], outs: o };
    },
  },
  {
    type: 'vacuum', name: 'Vacuum unit', blurb: 'Recovers more oil from residue by boiling it under vacuum.', w: 4, h: 4, cost: 900, cap: 20, fixed: 10, perKb: 0.9,
    ins: [L('Residue', 2)], outs: [R('Gas oil', 4, 0), R('Vacuum residue', 4, 3)],
    controls: [load, { key: 'c', label: 'Gas oil | residue', min: 920, max: 1080, step: 10, def: 1020, unit: '°F', help: 'Raise it for more cat cracker feed. Too high and the feed gets dirty.' }],
    plan: (m, dt) => {
      const ld = Number(m.set.load) / 100, want = 20 * ld * dt, v = Math.min(want, vol(m.ins[0].m));
      if (v < want * 0.02) return 'Waiting for residue';
      return { take: [v], outs: distill(part(m.ins[0].m, v), [Number(m.set.c)], 18 + Math.max(0, ld - 1) * 120), short: share(v, want) };
    },
  },
  {
    type: 'fcc', name: 'Cat cracker', blurb: 'Cracks heavy gas oil into gasoline and gas. The big money-maker.', w: 6, h: 5, cost: 2400, cap: 14, fixed: 26, perKb: 2.6,
    ins: [L('Gas oil', 2)], outs: [R('Gas', 6, 0, true), R('Cat gasoline', 6, 1), R('Cycle oil', 6, 3), R('Slurry oil', 6, 4)],
    controls: [{ ...load, max: 100 }, { key: 't', label: 'Reactor temperature', min: 920, max: 1060, step: 5, def: 985, unit: '°F', help: 'Hotter cracks more. Past a point, gasoline turns into gas.' }],
    plan: (m, dt, w) => {
      const air = 1 + 0.05 * Math.cos(2 * Math.PI * (w.hour - 4) / 24), want = 14 * Number(m.set.load) / 100 * air * dt, v = Math.min(want, vol(m.ins[0].m));
      if (v < want * 0.02) return 'Waiting for gas oil';
      const f = part(m.ins[0].m, v), gas = empty(), gso = empty(), lco = empty(), slu = empty();
      let mr = 0, sr = 0, rv = 0;
      for (let i = 0; i < N; i++) {
        if (SLICES[i].lo < 550) { moveSlice(f, i, 1, i < FIRST_LIQUID ? gas : SLICES[i].hi <= 400 ? gso : lco); continue; }
        mr += f[M + i]; sr += f[S + i]; rv += f[V + i];
      }
      const x = (Number(m.set.t) - 920) / 140, resid = 1 - fracBelow(f, 1040), dense = rv > 0 ? Math.max(0, mr / rv - 0.92) : 0;
      const coke = 0.07 + 0.03 * x + 0.35 * resid, yg = 0.13 + 0.06 * (x / 0.5) ** 1.8, yn = 0.47 - 0.4 * (x - 0.5) ** 2 - 0.2 * resid - 0.8 * dense;
      const heavy = Math.max(0.05, 1 - coke - yg - yn), yl = heavy * (0.5 + 0.1 * x), sG = sr * 0.45;
      gases(gas, [['C1C2', .18], ['C3=', .25], ['C3', .08], ['iC4', .21], ['C4=', .22], ['nC4', .06]], Math.max(0, mr * yg - sG * 34 / 32)); h2s(gas, sG);
      spread(gso, CATGAS, mr * yn, 0.755, sr * 0.04, 85 + 2.5 * (x - 0.5));
      spread(lco, LCO, mr * yl, 0.93, sr * 0.17, 33); spread(slu, SLURRY, mr * (heavy - yl), 1.02, sr * 0.25, 25);
      return {
        take: [v], outs: [gas, gso, lco, slu], lost: mr * coke, short: share(v, want),
        note: resid > 0.12 ? 'Feed has too much residue: making coke instead of gasoline' : undefined,
        commit: k => { w.book('fines', -sr * 0.09 * k * 300); w.stats.cracked += v * k; },
      };
    },
  },
  {
    type: 'alky', name: 'Alkylation unit', blurb: 'Joins cracked butylene and isobutane into superb gasoline.', w: 4, h: 4, cost: 1500, cap: 10, fixed: 12, perKb: 3,
    ins: [{ ...L('Butanes', 1), gas: true }], outs: [R('Alkylate', 4, 0), R('Leftover butanes', 4, 2, true)], controls: [],
    plan: (m, dt) => {
      const want = 10 * dt, v = Math.min(want, vol(m.ins[0].m));
      if (v < want * 0.01) return 'Waiting for butanes';
      const f = part(m.ins[0].m, v), alk = empty(), left = scaled(f, 1);
      const eat = (id: string, ratio: number, make: number, by: string, byV: number) => {
        const o = IX[id], iso = IX.iC4, r = Math.min(left[V + o], left[V + iso] / ratio) * 0.98; if (r <= 0) return;
        const mo = left[M + o] / left[V + o] * r, mi = left[M + iso] / left[V + iso] * r * ratio;
        for (const [k, a] of [[o, r], [iso, r * ratio]] as const) { const keep = 1 - a / left[V + k]; for (const c of [M, S, Q, V]) left[c + k] *= keep; }
        const sb = SLICES[IX[by]].sg; put(left, IX[by], r * byV, sb, 0, 92.5);
        spread(alk, ALKYLATE, mo + mi - r * byV * sb, (mo + mi - r * byV * sb) / (r * make), 0, 96.5);
      };
      eat('C4=', 1.2, 1.7, 'nC4', 0.1); eat('C3=', 1.6, 1.8, 'C3', 0.3);
      return { take: [v], outs: [alk, left], note: vol(alk) < v * 0.05 ? 'This gas has little butylene. Feed it cat cracker butanes' : undefined };
    },
  },
];
export const unit = (t: string) => UNITS.find(u => u.type === t)!;
export { CRUDES };
