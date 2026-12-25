import type { World } from './world';
/** The next thing a new player should do. `build` lights a button; `ports` lights two arrows. */
export interface Hint { text: string; build?: string; ports?: string[] }
export function coach(w: World): Hint {
  const of = (t: string) => w.machines.filter(m => m.type === t), t = of('terminal')[0], c = of('cdu')[0];
  if (!t) return { text: 'Crude oil arrives at a Crude terminal. Click its glowing button below, then click the left side of the site.', build: 'terminal' };
  if (!c) return { text: 'Now build a Crude unit to the right of it. It boils crude and splits it into six products.', build: 'cdu' };
  if (!w.links.some(l => l.b === c.id)) return { text: 'Pipe them together. Click the green arrow on the terminal, then the green arrow on the crude unit.', ports: [`${t.id}o0`, `${c.id}i0`] };
  const open = w.portsAt(c).filter(p => p.out && !w.links.some(l => l.a === c.id && l.ap === p.index));
  if (open.length) {
    const p = open[0], gas = p.index === 0, free = [...(gas ? of('flare') : []), ...of('dock')].filter(d => !w.links.some(l => l.b === d.id)).sort((a, b) => a.y - b.y)[0];
    if (free) return { text: `Pipe the ${p.def.name} away. Click one green arrow, then the other.`, ports: [p.key, `${free.id}i0`] };
    return gas ? { text: 'If any product has nowhere to go, the whole unit stops. Gas can be burned: build a Flare near the top.', build: 'flare' }
      : { text: `${p.def.name} can be sold. Build a Sales dock on the right, with room for ${open.length} in a column.`, build: 'dock' };
  }
  if (w.machines.some(m => m.built < 1)) return { text: 'All connected. Drones are still building. Press Tab to watch them up close, or click 3x to speed up time.' };
  return { text: 'Your refinery is running. Click 3x to speed up time, or press Tab to walk around in it.' };
}
