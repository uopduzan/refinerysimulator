// Construction, repairs on site, and picture quality. Run: npm run build && node tests/browser/jobs.mjs [screenshot folder] [build|leak|valve]
import { createRequire } from 'module';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const out = process.argv[2] === '-' ? '' : process.argv[2], only = process.argv[3], b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1280, height: 760 } });
const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && errors.push(m.text()));
const detail = r => p.evaluate(r => game.scene.renderer.setPixelRatio(r), r), shot = async n => { if (!out) return; await detail(1); await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/${n}.png` }); await detail(0.2); };
const ok = (v, m) => { if (!v) { console.error('FAIL', m, errors); process.exit(1); } }, wait = f => p.waitForFunction(f, null, { timeout: 25000 });
await p.goto(new URL('../../dist/index.html', import.meta.url).href); await p.waitForFunction(() => window.game); await p.evaluate(() => game.quality('medium')); await detail(0.2); await p.click('text=New game');
const walkIn = async () => { await p.evaluate(() => game.walk(true)); await wait(() => document.body.classList.contains('field') && game.field); }, walkOut = async () => { await p.evaluate(() => game.walk(false)); await wait(() => !document.body.classList.contains('field')); };
if (!only || only === 'build') {
  await p.evaluate(() => { const w = game.world; w.cash = 1e4; const t = game.act({ do: 'build', type: 'terminal', x: 30, y: 25, rot: 0 }), c = game.act({ do: 'build', type: 'cdu', x: 38, y: 23, rot: 0 }); game.act({ do: 'connect', a: t.id, ap: 0, b: c.id, bp: 0 }); game.run(0.28); });
  ok(await p.evaluate(() => game.world.machines.every(m => m.built > 0.05 && m.built < 1)), 'units are under construction'); await p.waitForTimeout(500); await shot('building-blueprint');
  await walkIn(); await p.evaluate(() => { game.field.spawn(game.world, game.world.machines[1]); game.field.body.z += 22; game.field.body.pitch = 0.22; }); await p.waitForTimeout(500); await shot('building-site');
  await p.evaluate(() => game.run(3)); await p.waitForTimeout(700); ok(await p.evaluate(() => game.world.machines.every(m => m.built === 1)), 'construction finishes'); await walkOut();
}
for (const kind of ['leak', 'valve']) {
  if (only && only !== kind) continue;
  await p.evaluate(kind => { game.start('simple'); game.run(2); const w = game.world; w.hazards = false; const l = w.links.filter(l => l.flow > 2).sort((a, b) => b.path.length - a.path.length)[0]; w.strike(l, kind); }, kind); await p.waitForSelector('#alerts:not([hidden]) button.main'); await shot(`${kind}-alert`);
  await p.click('#alerts button.main'); await wait(() => document.querySelector('#job')?.textContent.length > 5); await shot(`${kind}-far`);
  await p.evaluate(() => { const f = game.field, j = f.job(game.world), b = f.body; b.x = j.pos.x + 0.3; b.z = j.pos.z + (j.incident.kind === 'leak' ? 3 : 1.7); b.y = 0; b.yaw = 0; b.pitch = j.incident.kind === 'leak' ? 0.55 : 0.1; }); await wait(() => /Hold E/.test(document.querySelector('#job').textContent)); await shot(`${kind}-near`);
  await p.keyboard.down('e'); await wait(() => !game.world.incidents.length); await p.keyboard.up('e'); await walkOut();
}
if (!only || only === 'build') for (const q of ['low', 'medium', 'high']) { await walkIn(); await p.evaluate(q => { game.quality(q); game.scene.renderer.setPixelRatio(0.2); }, q); await p.waitForTimeout(500); ok(!errors.length, `quality ${q}`); await walkOut(); }
ok(!errors.length, 'page errors'); await b.close(); console.log('PASS', only ?? '');
