import { it } from 'vitest';
import { props, vol, describe as name } from '../src/sim/material';
import { complex, simple, topping } from '../src/sim/scenarios';
it.runIf(process.env.REPORT)('economics', () => {
  for (const [n, f] of Object.entries({ topping, simple, complex })) for (const c of ['light', 'medium', 'heavy']) {
    const { w, m } = f(c); for (let i = 0; i < 16 * 600; i++) w.step();
    const d = w.days.slice(4), avg = (k: string) => (d.reduce((a, x) => a + (x[k] ?? 0), 0) / d.length).toFixed(0);
    console.log(`\n${n} ${c}: net/day ${(d.reduce((a, x) => a + w.operating(x), 0) / d.length).toFixed(0)} sales ${avg('sales')} crude ${avg('crude')} opex ${avg('opex')} fines ${avg('fines')}`);
    console.log(' sold', Object.entries(w.soldLast).map(([k, v]) => `${k} ${v.v.toFixed(1)}@${(v.money / v.v).toFixed(0)}`).join(', '));
    for (const [k, x] of Object.entries(m)) { const b = x.ins[0]?.m; const p = b && vol(b) > 0 ? props(b) : null; console.log(`  ${k} ${x.type} ${(x.util * 100).toFixed(0)}% ${x.text} [${x.outFlow.map(v=>v.toFixed(1))}]` + (p ? ` | in: ${name(b!).name} S${p.sulfurPpm.toFixed(0)} oct${p.octane.toFixed(1)} cet${p.cetane.toFixed(0)} rvp${p.rvp.toFixed(1)}` : '') + (x.type === 'reformer' ? ` age ${x.age.toFixed(2)}` : '')); }
  }
}, 60000);
