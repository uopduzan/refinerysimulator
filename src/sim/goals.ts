import { PRODUCTS } from './data';
import type { World } from './world';

export interface Goal { title: string; steps: string[]; reward: number; unlock: string[]; progress: (w: World) => number; count: (w: World) => string }
const sold = (id: string, n: number) => ({ progress: (w: World) => (w.stats.sold[id] ?? 0) / n, count: (w: World) => `${Math.min(n, w.stats.sold[id] ?? 0).toFixed(0)} of ${n} kb` });
const best = (w: World) => Math.max(0, ...w.days.map(d => w.operating(d)));
const profit = (n: number) => ({ progress: (w: World) => best(w) / n, count: (w: World) => `Best day so far $${best(w).toFixed(0)}k of $${n}k` });

export const GOALS: Goal[] = [
  { title: 'Process your first crude', steps: ['Build a Crude terminal and a Crude unit to its right.', 'Click the terminal’s orange output, then the crude unit’s blue input.', 'Connect each crude unit output to its own Sales dock. Send Gas to a Flare or a dock.'], reward: 300, unlock: [],
    progress: w => Object.entries(w.stats.sold).filter(([k]) => k !== 'slop').reduce((a, [, v]) => a + v, 0) / 20, count: w => `${Math.min(20, Object.values(w.stats.sold).reduce((a, v) => a + v, 0)).toFixed(0)} of 20 kb sold` },
  { title: 'Sell 25 kb of jet fuel', steps: ['Jet comes from the Kerosene output.', 'Select the crude unit and move its cut points to widen the kerosene cut.', 'Go too wide and the jet fails its specification.'], reward: 600, unlock: ['reformer', 'blender'], ...sold('jet', 25) },
  { title: 'Sell 25 kb of Gasoline 87', steps: ['Send Naphtha to a Reformer to raise its octane.', 'Mix Reformate with some Light naphtha in a Blender.', 'Watch the octane in the blender panel. Send the blend to a dock.'], reward: 900, unlock: ['hydrotreater', 'sulfur', 'gasplant', 'h2plant'], ...sold('gasoline', 25) },
  { title: 'Sell 30 kb of Road diesel', steps: ['Send Diesel and the reformer’s Hydrogen to a Hydrotreater.', 'Its Sour gas must go to a Sulfur plant (or a flare, for a fine).', 'Now cheaper sour crude starts to pay.'], reward: 1500, unlock: ['vacuum', 'fcc'], ...sold('diesel', 30) },
  { title: 'Crack 40 kb of gas oil', steps: ['Send Residue to a Vacuum unit.', 'Send its Gas oil to the Cat cracker.', 'Pipe Cat gasoline to the Blender, and also to a dock with that pipe set to Overflow only.'], reward: 1500, unlock: ['alky'], progress: w => w.stats.cracked / 40, count: w => `${Math.min(40, w.stats.cracked).toFixed(0)} of 40 kb` },
  { title: 'Earn $500k in a single day', steps: ['Turn cracked butanes into alkylate to lift your whole gasoline pool.', 'Try Sierra Heavy crude. Can your plant handle it?'], reward: 0, unlock: [], ...profit(500) },
];
export { PRODUCTS };
