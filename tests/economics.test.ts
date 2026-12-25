import { describe, expect, it } from 'vitest';
import { complex, simple, topping } from '../src/sim/scenarios';
import { TICKS_PER_DAY, World } from '../src/sim/world';
const run = (w: World, days: number) => { for (let i = 0; i < days * TICKS_PER_DAY; i++) w.step(); };

describe('economics follow the book (Leffler tables 20-2 to 20-4)', () => {
  const daily = (f: typeof simple, crude: string) => { const { w } = f(crude); w.cash = 1e5; run(w, 6); const d = w.days.slice(3); return d.reduce((a, x) => a + w.operating(x), 0) / d.length; };
  it('a topping plant profits on light crude and loses on heavy', () => { expect(daily(topping, 'light')).toBeGreaterThan(0); expect(daily(topping, 'heavy')).toBeLessThan(0); }, 20000);
  it('a complex refinery prefers heavy crude to light', () => { expect(daily(complex, 'heavy')).toBeGreaterThan(daily(complex, 'light')); }, 20000);
  it('conversion units beat a topping plant', () => { expect(daily(complex, 'medium')).toBeGreaterThan(daily(topping, 'light')); }, 20000);
});

