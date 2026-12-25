/**
 * Everything a player can do to the plant, as plain data.
 * Co-op needs this: one machine runs the world, and every player only sends commands.
 */
import { drillFire, pinned, repair, sendFireCrew } from './disaster';
import { Incident, Link, Machine, World } from './world';
export type Command =
  | { do: 'build'; type: string; x: number; y: number; rot: number } | { do: 'remove'; id: number }
  | { do: 'connect'; a: number; ap: number; b: number; bp: number } | { do: 'unlink'; id: number } | { do: 'overflow'; id: number; on: boolean }
  | { do: 'set'; id: number; key: string; value: number | string | boolean } | { do: 'regenerate'; id: number }
  | { do: 'contract' } | { do: 'crew'; id: number } | { do: 'fix'; id: number } | { do: 'drill'; kind: Drill }
  | { do: 'firecrew'; id: number } | { do: 'hose'; id: number; on: boolean } | { do: 'repair'; id: number };
/** What a crew can practice. */
export type Drill = Incident['kind'] | 'fire';
/** Returns the new unit or pipe, true, or a reason it was refused. Players may act on things that just disappeared. */
export function apply(w: World, c: Command): Machine | Link | true | string {
  const gone = 'That is no longer there', m = 'id' in c ? w.machines.find(m => m.id === c.id) : undefined, l = 'id' in c ? w.links.find(l => l.id === c.id) : undefined;
  switch (c.do) {
    case 'build': return w.build(c.type, c.x, c.y, c.rot);
    case 'remove': if (!m) return gone; { const no = pinned(w, m); if (no) return no; } w.remove(m); return true;
    case 'connect': { const p = w.ports(), a = p.find(p => p.out && p.machine.id === c.a && p.index === c.ap), b = p.find(p => !p.out && p.machine.id === c.b && p.index === c.bp); return a && b ? w.connect(a, b) : gone; }
    case 'unlink': if (!l) return gone; { const no = pinned(w, l); if (no) return no; } w.unlink(l); return true;
    case 'overflow': if (!l) return gone; l.overflow = c.on; return true;
    case 'set': if (!m) return gone; if (!(c.key in m.set) && c.key !== 'hold') return 'No such setting'; m.set[c.key] = c.value; return true;
    case 'regenerate': if (!m) return gone; return w.regenerate(m) !== false || 'Not possible now';
    case 'contract': w.acceptContract(); return true;
    case 'crew': return w.sendCrew(c.id) || 'Not enough cash, or a crew is already there';
    case 'drill': { const i = c.kind === 'fire' ? drillFire(w) : w.drill(c.kind); return typeof i === 'string' ? i : true; }
    case 'fix': return w.fix(c.id) || gone;
    case 'firecrew': return sendFireCrew(w, c.id);
    case 'hose': { const d = w.disasters.find(d => d.id === c.id); if (!d) return gone; d.hose = c.on; return true; }
    case 'repair': return m ? repair(w, m) : gone;
  }
}
