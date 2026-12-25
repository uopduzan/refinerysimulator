import { readFileSync, existsSync } from 'fs';
import { expect, test } from 'vitest';
import { EQUIPMENT } from '../src/field/equipment';
import { UNITS } from '../src/sim/units';
const info = JSON.parse(readFileSync(new URL('../assets/scenery.json', import.meta.url), 'utf8')) as Record<string, { w: number; d: number }>;
test('every piece of equipment has a model of the size its entry says', () => {
  expect(new Set(EQUIPMENT.map(e => e.id)).size).toBe(EQUIPMENT.length);
  for (const e of EQUIPMENT) { expect(info[e.id], e.id).toMatchObject({ w: e.w * 8, d: e.h * 8 }); expect(existsSync(new URL(`../assets/scenery/${e.id}.glbz`, import.meta.url)), e.id).toBe(true); for (const t of e.near) expect(UNITS.some(u => u.type === t), `${e.id} near ${t}`).toBe(true); }
});
test('every unit has some equipment that serves it', () => { for (const u of UNITS) expect(EQUIPMENT.some(e => e.near.includes(u.type)), u.type).toBe(true); });
