import { FIRST_LIQUID, IX, M, Material, N, SLICES, V, empty, fracBelow, mid, props, put } from './material';

export interface Crude { id: string; name: string; note: string; price: number; k: number; sulfur: number; curve: [number, number][]; color: string }
/** Fictional crudes. curve = [°F, cumulative volume %] from 90°F up; `light` gases make up the start. */
export const CRUDES: Crude[] = [
  { id: 'light', name: 'Bayou Light Sweet', note: 'Easy to run, little sulfur, expensive.', price: 58, k: 12.0, sulfur: 0.003, color: '#c98a3c',
    curve: [[90, 3], [160, 8], [220, 15], [315, 28], [450, 46], [650, 67], [800, 79], [1000, 91], [1400, 100]] },
  { id: 'medium', name: 'Mesa Medium Sour', note: 'Cheaper. Needs sulfur removal to earn its keep.', price: 56, k: 11.8, sulfur: 0.018, color: '#8b5a2b',
    curve: [[90, 2], [160, 6], [220, 11], [315, 21], [450, 37], [650, 57], [800, 70], [1000, 85], [1400, 100]] },
  { id: 'heavy', name: 'Sierra Heavy Sour', note: 'Very cheap, very dirty, mostly residue.', price: 47, k: 11.5, sulfur: 0.032, color: '#4f3322',
    curve: [[90, 1], [160, 3], [220, 6], [315, 13], [450, 25], [650, 42], [800, 54], [1000, 71], [1400, 100]] },
];

const interp = (c: [number, number][], t: number) => {
  if (t <= c[0][0]) return c[0][1];
  for (let i = 1; i < c.length; i++) if (t <= c[i][0]) { const [a, p] = c[i - 1], [b, q] = c[i]; return p + ((q - p) * (t - a)) / (b - a); }
  return 100;
};
const cache = new Map<string, Material>();
/** One barrel (thousand barrels) of a crude. */
export function crudeMaterial(id: string): Material {
  const hit = cache.get(id); if (hit) return hit;
  const c = CRUDES.find(x => x.id === id)!, m = empty(), light = c.curve[0][1] / 100;
  for (const [g, f] of [['C1C2', 0.05], ['C3', 0.3], ['iC4', 0.2], ['nC4', 0.45]] as const) put(m, IX[g], light * f, SLICES[IX[g]].sg, 0, 92.5);
  const shape = (t: number) => Math.exp((t - 900) / 250);
  let wt = 0, sw = 0;
  for (let i = FIRST_LIQUID; i < N; i++) {
    const s = SLICES[i], t = mid(i), v = (interp(c.curve, s.hi) - interp(c.curve, s.lo)) / 100, sg = Math.cbrt(t + 460) / c.k;
    const q = t < 160 ? 70 : t < 220 ? 57 : t < 315 ? 50 : t < 400 ? 42 : (c.k > 11.9 ? 54 : c.k > 11.7 ? 51 : 46);
    put(m, i, v, sg, 0, q); wt += v * sg; sw += v * sg * shape(t);
  }
  const total = wt + light * 0.55;
  for (let i = FIRST_LIQUID; i < N; i++) m[2 * N + i] = m[M + i] * shape(mid(i)) * (c.sulfur * total / sw);
  cache.set(id, m); return m;
}

export interface Spec { label: string; ok: boolean; have: string; need: string }
export interface Product { id: string; name: string; price: number; depth: number; check: (m: Material) => Spec[] }
const max = (label: string, v: number, lim: number, f = (x: number) => x.toFixed(1)): Spec => ({ label, ok: v <= lim, have: f(v), need: `max ${f(lim)}` });
const min = (label: string, v: number, lim: number, f = (x: number) => x.toFixed(1)): Spec => ({ label, ok: v >= lim, have: f(v), need: `min ${f(lim)}` });
const ppm = (x: number) => (x >= 10000 ? `${(x / 10000).toFixed(2)}%` : `${x.toFixed(x < 100 ? 1 : 0)} ppm`);
const pct = (x: number) => `${(x * 100).toFixed(1)}%`, deg = (x: number) => `${x.toFixed(0)}°F`;

export const PRODUCTS: Product[] = [
  { id: 'gasoline', name: 'Gasoline 87', price: 96, depth: 90, check: m => { const p = props(m); return [min('Octane', p.octane, 87), max('Vapor pressure (psi)', p.rvp, 9), max('Sulfur', p.sulfurPpm, 150, ppm), max('90% boils by', p.t90, 385, deg)]; } },
  { id: 'jet', name: 'Jet fuel', price: 87, depth: 45, check: m => { const p = props(m); return [max('Sulfur', p.sulfurPpm, 2500, ppm), max('Too light (under 300°F)', fracBelow(m, 300), 0.1, pct), max('Too heavy (over 550°F)', 1 - fracBelow(m, 550), 0.1, pct)]; } },
  { id: 'diesel', name: 'Road diesel', price: 89, depth: 70, check: m => { const p = props(m); return [max('Sulfur', p.sulfurPpm, 15, ppm), min('Cetane', p.cetane, 40), max('Too light (under 320°F)', fracBelow(m, 320), 0.05, pct), max('90% boils by', p.t90, 690, deg)]; } },
  { id: 'heating', name: 'Heating oil', price: 75, depth: 45, check: m => { const p = props(m); return [max('Sulfur', p.sulfurPpm, 10000, ppm), max('Too light (under 320°F)', fracBelow(m, 320), 0.05, pct), max('90% boils by', p.t90, 730, deg)]; } },
  { id: 'naphtha', name: 'Naphtha', price: 64, depth: 50, check: m => { const p = props(m); return [max('Gas content', p.gas, 0.08, pct), max('90% boils by', p.t90, 400, deg)]; } },
  { id: 'fueloil', name: 'Fuel oil', price: 55, depth: 60, check: m => { const p = props(m); return [max('Sulfur', p.sulfurPpm, 40000, ppm), min('Thin enough (under 1,000°F)', fracBelow(m, 1000), 0.25, pct), max('Too light (under 350°F)', fracBelow(m, 350), 0.05, pct)]; } },
  { id: 'lpg', name: 'LPG', price: 46, depth: 30, check: m => { const p = props(m); let l = 0; for (const k of ['C3=', 'C3', 'iC4', 'C4=', 'nC4']) l += m[V + IX[k]]; return [min('Propane and butane', p.vol ? l / p.vol : 0, 0.85, pct), max('Hydrogen sulfide', p.h2s, 0.001, pct)]; } },
  { id: 'asphalt', name: 'Asphalt', price: 41, depth: 40, check: m => [min('Heavy enough (over 800°F)', 1 - fracBelow(m, 800), 0.8, pct)] },
  { id: 'fuelgas', name: 'Fuel gas', price: 20, depth: 40, check: m => { const p = props(m); return [min('Gas content', p.gas, 0.9, pct), max('Hydrogen sulfide', p.h2s, 0.002, pct)]; } },
];
export const SLOP_PRICE = 34;
export const productById = (id: string) => PRODUCTS.find(p => p.id === id);
export const passes = (p: Product, m: Material) => p.check(m).every(s => s.ok);
