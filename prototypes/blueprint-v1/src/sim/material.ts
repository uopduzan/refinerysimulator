/**
 * A Material is an amount of oil or gas described as boiling-range slices.
 * Four values are kept per slice, all of which simply add when streams mix:
 *   volume (thousand barrels), mass (volume x specific gravity),
 *   sulfur mass, and quality x volume.
 * Quality means octane for slices boiling below 400°F and cetane above that.
 */
export interface Slice { id: string; lo: number; hi: number; sg: number; rvp: number }

const gas = (id: string, t: number, sg: number, rvp: number): Slice => ({ id, lo: t, hi: t, sg, rvp });
const cut = (lo: number, hi: number, rvp: number): Slice => ({ id: `${lo}-${hi}`, lo, hi, sg: 0, rvp });

export const SLICES: Slice[] = [
  gas('H2', -423, 0.07, 2000), gas('H2S', -76, 0.79, 500), gas('C1C2', -160, 0.34, 900),
  gas('C3=', -54, 0.52, 230), gas('C3', -44, 0.507, 190),
  gas('iC4', 11, 0.563, 71), gas('C4=', 21, 0.6, 62), gas('nC4', 31, 0.584, 52),
  cut(90, 160, 16), cut(160, 220, 6), cut(220, 260, 2), cut(260, 315, 1), cut(315, 350, 0.5), cut(350, 400, 0.2),
  cut(400, 450, 0), cut(450, 500, 0), cut(500, 550, 0), cut(550, 600, 0), cut(600, 650, 0), cut(650, 700, 0),
  cut(700, 750, 0), cut(750, 800, 0), cut(800, 900, 0), cut(900, 1000, 0), cut(1000, 1100, 0), cut(1100, 1400, 0),
];
export const N = SLICES.length;
export const IX: Record<string, number> = Object.fromEntries(SLICES.map((s, i) => [s.id, i]));
export const FIRST_LIQUID = IX['90-160'];
export const mid = (i: number) => (SLICES[i].lo + SLICES[i].hi) / 2;

export type Material = Float64Array;
export const V = 0, M = N, S = 2 * N, Q = 3 * N;
export const empty = (): Material => new Float64Array(4 * N);
export const clone = (m: Material): Material => new Float64Array(m);

const sum = (m: Material, off: number, a = 0, b = N) => { let t = 0; for (let i = a; i < b; i++) t += m[off + i]; return t; };
export const vol = (m: Material) => sum(m, V);
export const mass = (m: Material) => sum(m, M);
export const sulfur = (m: Material) => sum(m, S);

export function add(into: Material, m: Material, k = 1) { for (let i = 0; i < into.length; i++) into[i] += m[i] * k; return into; }
export function scaled(m: Material, k: number): Material { const r = empty(); for (let i = 0; i < r.length; i++) r[i] = m[i] * k; return r; }

/** Remove v barrels of the mixture and return them. */
export function draw(m: Material, v: number): Material {
  const t = vol(m);
  if (t <= 0 || v <= 0) return empty();
  const k = Math.min(1, v / t), r = scaled(m, k);
  if (k === 1) m.fill(0); else for (let i = 0; i < m.length; i++) m[i] -= r[i];
  return r;
}

/** Add one slice, by volume. */
export function put(m: Material, i: number, v: number, sg: number, sFrac: number, q: number) {
  m[V + i] += v; m[M + i] += v * sg; m[S + i] += v * sg * sFrac; m[Q + i] += v * q;
}
/** Move a fraction of one slice from a feed into an output. */
export function moveSlice(from: Material, i: number, f: number, into: Material) {
  for (const o of [V, M, S, Q]) into[o + i] += from[o + i] * f;
}

const softplus = (x: number) => (x > 40 ? x : Math.log1p(Math.exp(x)));
/** Share of a slice that boils below a cut point. `w` is how sloppy the separation is, in °F. */
export function below(i: number, cutF: number, w: number): number {
  const { lo, hi } = SLICES[i];
  if (hi === lo) return 1 / (1 + Math.exp(Math.max(-40, Math.min(40, (lo - cutF) / w))));
  return (w / (hi - lo)) * (softplus((cutF - lo) / w) - softplus((cutF - hi) / w));
}

/** Split a feed at rising cut points into cuts.length + 1 products, lightest first. */
export function distill(feed: Material, cuts: number[], w: number): Material[] {
  const outs = Array.from({ length: cuts.length + 1 }, empty);
  for (let i = 0; i < N; i++) {
    if (feed[V + i] === 0) continue;
    let prev = 0;
    cuts.forEach((c, k) => { const b = Math.max(prev, below(i, c, w)); moveSlice(feed, i, b - prev, outs[k]); prev = b; });
    moveSlice(feed, i, 1 - prev, outs[cuts.length]);
  }
  return outs;
}

export interface Props {
  vol: number; sg: number; api: number; sulfurPpm: number; octane: number; cetane: number; rvp: number;
  t90: number; h2s: number; gas: number; hydrogen: number;
}
/** Volume fraction boiling below a temperature. */
export function fracBelow(m: Material, t: number): number {
  const total = vol(m); if (total <= 0) return 0;
  let v = 0;
  for (let i = 0; i < N; i++) {
    const { lo, hi } = SLICES[i];
    v += m[V + i] * (hi <= t ? 1 : lo >= t ? 0 : (t - lo) / (hi - lo));
  }
  return v / total;
}
export function tempAt(m: Material, frac: number): number {
  const want = vol(m) * frac; let v = 0;
  const order = SLICES.map((_, i) => i).sort((a, b) => mid(a) - mid(b));
  for (const i of order) {
    const x = m[V + i];
    if (v + x >= want && x > 0) return SLICES[i].lo + (SLICES[i].hi - SLICES[i].lo) * ((want - v) / x);
    v += x;
  }
  return 0;
}
export function props(m: Material): Props {
  const v = vol(m), w = mass(m);
  if (v <= 1e-12) return { vol: 0, sg: 0, api: 0, sulfurPpm: 0, octane: 0, cetane: 0, rvp: 0, t90: 0, h2s: 0, gas: 0, hydrogen: 0 };
  let ov = 0, o = 0, cv = 0, c = 0, r = 0;
  for (let i = 0; i < N; i++) {
    r += m[V + i] * SLICES[i].rvp;
    if (SLICES[i].hi <= 400) { ov += m[V + i]; o += m[Q + i]; } else { cv += m[V + i]; c += m[Q + i]; }
  }
  const sg = w / v;
  return {
    vol: v, sg, api: 141.5 / sg - 131.5, sulfurPpm: (sulfur(m) / w) * 1e6,
    octane: ov / v > 0.02 ? o / ov : 0, cetane: cv / v > 0.02 ? c / cv : 0, rvp: r / v,
    t90: tempAt(m, 0.9), h2s: m[IX.H2S] / v, gas: sum(m, V, 0, FIRST_LIQUID) / v, hydrogen: m[IX.H2] / v,
  };
}

/** Plain name and display color for whatever is in a pipe or tank. */
export function describe(m: Material): { name: string; color: string } {
  const p = props(m);
  if (p.vol < 1e-9) return { name: 'Empty', color: '#6b6f73' };
  if (p.gas > 0.6) {
    if (p.hydrogen > 0.7) return { name: 'Hydrogen', color: '#e8f6ff' };
    if (p.h2s > 0.01) return { name: 'Sour gas', color: '#c6e03a' };
    const c4 = (m[IX.iC4] + m[IX['C4=']] + m[IX.nC4]) / p.vol, c3 = (m[IX.C3] + m[IX['C3=']]) / p.vol;
    if (c4 > 0.7) return { name: 'Butanes', color: '#8fd3f0' };
    if (c3 > 0.7) return { name: 'Propane', color: '#6fb7ff' };
    return { name: 'Light gas', color: '#a9c4ff' };
  }
  const t10 = tempAt(m, 0.1), t50 = tempAt(m, 0.5);
  if (p.t90 - t10 > 750) return { name: 'Crude oil', color: '#7a4a26' };
  if (t50 < 340) {
    if (p.octane >= 94 && p.octane < 98 && p.rvp > 3.6 && p.sulfurPpm < 5) return { name: 'Alkylate', color: '#ff9ed2' };
    if (p.octane >= 80) return { name: 'Gasoline', color: '#ff7d6b' };
    return p.rvp > 6 ? { name: 'Light naphtha', color: '#ffe08a' } : { name: 'Naphtha', color: '#ffc94d' };
  }
  if (t50 < 480) return { name: 'Kerosene', color: '#5fd6b0' };
  if (t50 < 700) return { name: p.cetane < 40 ? 'Cycle oil' : 'Diesel', color: p.cetane < 40 ? '#9a8f3c' : '#4fae5a' };
  if (fracBelow(m, 1050) > 0.85) return { name: 'Gas oil', color: '#b07a2e' };
  return fracBelow(m, 1000) > 0.25 ? { name: 'Residue', color: '#5a3a2c' } : { name: 'Vacuum residue', color: '#3d2b28' };
}
