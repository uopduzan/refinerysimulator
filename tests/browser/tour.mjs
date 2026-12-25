// The guided tour on foot. Run: npm run build && node tests/browser/tour.mjs [screenshot folder] [only these unit types, comma separated]
import { createRequire } from 'module';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const out = process.argv[2], only = process.argv[3]?.split(','), b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1280, height: 760 } });
const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && errors.push(m.text()));
const detail = r => p.evaluate(r => { game.scene.renderer.setPixelRatio(r); globalThis.draw = r === 1; if (game.field) game.field.scene.visible = draw; }, r), shot = async n => { if (!out) return; await detail(1); await p.waitForTimeout(1200); await p.screenshot({ path: `${out}/${n}.png` }); await detail(0.2); };
const ok = (v, m) => { if (!v) { console.error('FAIL', m, errors); process.exit(1); } }, wait = f => p.waitForFunction(f, null, { timeout: 25000 }), title = () => p.textContent('#tour h2');
await p.goto(new URL('../../dist/index.html', import.meta.url).href); await p.waitForFunction(() => window.game); await p.evaluate(() => game.quality('medium')); await detail(0.2); await p.click('text=Tour a complete refinery'); await wait(() => document.querySelector('#tour h2'));
await p.evaluate(() => { game.world.tick -= Math.round((game.world.hour - 11) * 25); });
const types = await p.evaluate(() => game.tour.list.map(id => game.world.byId(id).type)); ok(types.length === 14 && types[0] === 'terminal' && types[1] === 'cdu', `the tour covers all units in order: ${types}`);
for (let i = 0; i < types.length; i++) {
  if (i) { const was = await title(); await p.keyboard.press('n'); await p.waitForFunction(t => document.querySelector('#tour h2').textContent !== t, was, { timeout: 25000 }); }
  if (only && !only.includes(types[i])) continue;
  await p.keyboard.press('g'); await wait(() => /You are here/.test(document.querySelector('#tour').textContent)); await p.evaluate(third => { game.field.third = third; game.field.body.pitch = 0.18; }, i % 2 === 1); await shot(`tour-${i + 1}-${types[i]}`);
}
await p.keyboard.press('h'); await wait(() => document.querySelector('#tour').hidden); ok(!errors.length, 'page errors'); await b.close(); console.log('PASS tour');
