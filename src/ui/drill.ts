/** Buttons that set off each disaster, for looking at the effects. Only in `npm run drill`; the real game has no such buttons. */
import { ignite, repair, rupture } from '../sim/disaster';
import { crudeMaterial } from '../sim/data';
import { scaled, vol } from '../sim/material';
import type { Machine, World } from '../sim/world';
import { h } from './ui';

export function drillPanel(world: () => World, chosen: () => Machine | null, look: (m: Machine) => void) {
  const pick = (type: string) => { const c = chosen(), w = world(); return c?.type === type ? c : w.machines.find(m => m.type === type && m.built >= 1); };
  const sure = (type: string) => { let m = pick(type); const w = world(); if (!m) { const was = [w.instant, w.sandbox, w.cash] as const; w.instant = w.sandbox = true; w.cash = 1e6; for (let y = 48; y > 2 && !m; y--) for (let x = 4; x < 86 && !m; x++) { const r = w.build(type, x, y); if (typeof r !== 'string') m = r; } [w.instant, w.sandbox, w.cash] = was; } return m!; };
  const fire = (m: Machine, boom: boolean, kind?: 'gas') => { m.damage = m.mend = m.strain = 0; const w = world(), d = ignite(w, m, kind); if (d && boom) { d.heat = 0.9; d.boom = 0.97; } look(m); };
  const acts: [string, () => void][] = [
    ['Pipe jet fire', () => { const w = world(), l = w.links.filter(l => l.flow > 2 && l.path.length > 5).sort((a, b) => b.flow - a.flow)[0]; if (l) { rupture(w, l, undefined, 'jet'); look(w.byId(l.a)); } }],
    ['Unit fire', () => fire(chosen() ?? pick('cdu')!, false)], ['Explosion', () => { const c = chosen(); fire(c && !['tank', 'sulfur', 'alky'].includes(c.type) ? c : pick('cdu')!, true); }],
    ['Tank fire', () => { const m = sure('tank'); if (vol(m.ins[0].m) < 90) m.ins[0].m = m.outs[0].m = scaled(crudeMaterial('medium'), 110); fire(m, false); }], ['Boilover', () => { const m = sure('tank'); if (vol(m.ins[0].m) < 90) m.ins[0].m = m.outs[0].m = scaled(crudeMaterial('medium'), 110); fire(m, true); }],
    ['Toxic gas', () => fire(pick('sulfur') ?? pick('alky') ?? pick('cdu')!, false, 'gas')], ['Night or day', () => { world().tick += 300; }],
    ['Put all out', () => { for (const d of world().disasters) d.heat = 1e-6, d.hose = true; }], ['Repair all', () => { const w = world(); w.cash += 5000; for (const m of w.machines) repair(w, m); }],
  ];
  document.body.append(h('div', { id: 'drill', className: 'panel', style: 'position:fixed;left:50%;bottom:132px;transform:translateX(-50%);display:flex;flex-wrap:wrap;gap:6px;padding:8px;z-index:3;max-width:94vw' }, h('b', { style: 'align-self:center' }, 'Drill'), ...acts.map(([t, f]) => h('button', { onclick: (e: Event) => { f(); (e.target as HTMLElement).blur(); } }, t))));
}
