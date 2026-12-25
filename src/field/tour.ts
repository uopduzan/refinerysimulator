/** A guided walk that follows the oil through the plant. Text only; the site view draws it. */
import { describe } from '../sim/material';
import { unit } from '../sim/units';
import { Link, Machine, World } from '../sim/world';
import { complex } from '../sim/scenarios';

const ABOUT: Record<string, string> = {
  terminal: 'Crude oil arrives here by pipeline. Everything you will see today starts as this one brown liquid.',
  cdu: 'The furnace boils the crude, and the tall column sorts it by boiling point. Light vapors leave near the top and heavy oil leaves at the bottom.',
  h2plant: 'Natural gas and steam react in hot tubes to make hydrogen. The units that remove sulfur cannot run without it.',
  hydrotreater: 'Hydrogen and hot catalyst strip sulfur out of the oil. The thick-walled reactor holds high pressure.',
  reformer: 'Reshapes low-octane naphtha into high-octane gasoline. The row of furnaces reheats the oil between reactors, and hydrogen comes off as a bonus.',
  sulfur: 'Turns poisonous hydrogen sulfide into solid yellow sulfur that can be sold.',
  gasplant: 'Tall, thin columns separate gases that are very alike: fuel gas, propane, and butanes.',
  vacuum: 'Boils the heaviest oil again. Under vacuum it boils at a lower temperature, before it can turn to coke. That is why the column is so wide.',
  fcc: 'The biggest money-maker. Hot powdered catalyst circulates between two vessels and cracks heavy oil into gasoline. Burning coke off the catalyst supplies the heat.',
  alky: 'Joins small gas molecules into alkylate, one of the best gasoline ingredients.',
  blender: 'Mixes the gasoline streams so the final fuel meets its octane and sulfur limits at the lowest cost.',
  tank: 'Stores finished product. The roof floats on the liquid, so its height shows how full the tank is.',
  dock: 'Finished fuel is tested by the lab and loaded for sale. The journey ends here.',
  flare: 'The safety valve of the whole plant. It burns gas that has nowhere else to go.',
};
/** Every type of unit in the plant once, in the order the oil meets them. The flare and docks come last. */
export function stops(w: World): Machine[] {
  const seen = new Set<number>(), order: Machine[] = [], queue = w.machines.filter(m => m.type === 'terminal'); for (const m of queue) seen.add(m.id);
  const pull = () => { while (queue.length) { const m = queue.shift()!; order.push(m); for (const l of w.links.filter(l => l.a === m.id).sort((a, b) => a.ap - b.ap)) if (!seen.has(l.b)) { seen.add(l.b); queue.push(w.byId(l.b)); } } };
  pull(); for (const m of w.machines) if (!seen.has(m.id)) { seen.add(m.id); queue.push(m); pull(); }
  const types = new Set<string>(), once = order.filter(m => !types.has(m.type) && types.add(m.type)), last = ['blender', 'tank', 'flare', 'dock']; return [...once.filter(m => !last.includes(m.type)), ...last.flatMap(t => once.filter(m => m.type === t))].map(m => (m.type === 'dock' ? w.machines.find(d => d.type === 'dock' && w.links.some(l => l.b === d.id && w.byId(l.a).type === 'tank')) ?? m : m));
}
export interface Flow { link: Link; text: string }
export function about(w: World, m: Machine) {
  const say = (l: Link, other: number, word: string) => ({ link: l, text: `${describe(l.sample).name === 'Empty' ? unit(w.byId(l.a).type).outs[l.ap].name : describe(l.sample).name} ${word} the ${unit(w.byId(other).type).name}, ${l.flow.toFixed(1)} kb/d` });
  return { name: unit(m.type).name, text: ABOUT[m.type] ?? unit(m.type).blurb, in: w.links.filter(l => l.b === m.id).map(l => say(l, l.a, 'from')) as Flow[], out: w.links.filter(l => l.a === m.id).map(l => say(l, l.b, 'to')) as Flow[] };
}
/** A complete refinery with every type of unit, already running. */
export function tourPlant() {
  const { w, m } = complex(), cash = w.cash; w.cash = 1e6; const l = w.links.find(l => l.a === m.b.id && l.b === m.g.id)!; w.unlink(l); const t = w.build('tank', 81, 22);
  if (typeof t !== 'string') { const p = w.ports(), at = (id: number, out: boolean) => p.find(q => q.machine.id === id && q.out === out)!; w.connect(at(m.b.id, true), at(t.id, false)); w.connect(at(t.id, true), at(m.g.id, false)); } w.cash = cash; w.today = {}; for (let i = 0; i < 1500; i++) w.step(); return w;
}
