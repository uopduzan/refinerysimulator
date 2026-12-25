import { expect, it } from 'vitest';
import { coach } from '../src/sim/coach';
import { World } from '../src/sim/world';

const map = (w: World) => Array.from({ length: 30 }, (_, y) => Array.from({ length: 34 }, (_, x) => { const p = w.ports().find(p => p.x === x + 14 && p.y === y + 7), l = w.links.findIndex(l => l.path.some(c => c.x === x + 14 && c.y === y + 7)); return p ? (p.out ? 'O' : 'I') : l >= 0 ? String(l) : w.machineAt(x + 14, y + 7) ? '#' : '.'; }).join('')).join('\n');

it('a player who only follows the hints completes the first goal', () => {
  const w = new World(3), spots: Record<string, [number, number][]> = { terminal: [[16, 25]], cdu: [[23, 23]], flare: [[34, 9]], dock: [[40, 13], [40, 18], [40, 23], [40, 28], [40, 33]] };
  for (let i = 0; i < 30; i++) {
    const h = coach(w);
    if (h.build) { const r = w.build(h.build, ...spots[h.build].shift()!); if (typeof r === 'string') throw new Error(r); }
    else if (h.ports) { const [a, b] = h.ports.map(k => w.ports().find(p => p.key === k)!), r = w.connect(a, b); if (typeof r === 'string') throw new Error(`${h.text} ${r}\n${map(w)}`); }
    else break;
  }
  for (let i = 0; i < 1800; i++) w.step();
  expect(w.goal).toBe(1);
});
