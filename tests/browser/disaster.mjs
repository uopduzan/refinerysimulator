// Fires, explosions, firefighting, and rebuilding. Run: npm run build && node tests/browser/disaster.mjs [screenshot folder] [fight|crew|blast|plant|kinds]
import { createRequire } from 'module';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const out = process.argv[2] === '-' ? '' : process.argv[2], only = process.argv[3], b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1280, height: 760 } });
const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && errors.push(m.text()));
const detail = r => p.evaluate(r => game.scene.renderer.setPixelRatio(r), r), shot = async n => { if (!out) return; await detail(1); await p.waitForTimeout(1500); await p.screenshot({ path: `${out}/${n}.png` }); await detail(0.2); };
const ok = (v, m) => { if (!v) { console.error('FAIL', m, errors); process.exit(1); } }, wait = async (f, m) => { try { await p.waitForFunction(f, null, { timeout: 30000 }); } catch { ok(false, m); } }, want = k => !only || only === k;
await p.goto(new URL('../../dist/index.html', import.meta.url).href); await p.waitForFunction(() => window.game); await p.evaluate(() => game.quality('medium')); await detail(0.2); await p.click('text=New game');
const fresh = () => p.evaluate(() => { game.start('simple'); game.run(2); game.world.hazards = false; game.world.cash = 9000; }), unit = 'game.world.machines.find(m => m.type === "cdu")', alert = t => p.click(`#alerts button:has-text("${t}")`, { timeout: 30000 });
if (want('fight')) {
  await fresh(); await p.evaluate(u => { game.ignite(game.world, eval(u)); }, unit); await p.waitForSelector('#alerts .fire'); await shot('fire-alert');
  await alert('Fight it on site'); await wait(() => game.field && /Fire monitor/.test(document.querySelector('#job')?.textContent), 'the way to the monitor is shown'); await shot('fire-far');
  await p.evaluate(() => { const f = game.field, q = f.fight(game.world), b = f.body; b.x = q.post.at.x - Math.sin(q.post.yaw) * 1.5; b.z = q.post.at.z - Math.cos(q.post.yaw) * 1.5; b.yaw = q.post.yaw + Math.PI; b.pitch = 0.12; }); await wait(() => /Hold E to spray/.test(document.querySelector('#job').textContent), 'the monitor can be used');
  await p.keyboard.down('e'); await wait(() => /On target/.test(document.querySelector('#job').textContent), 'the water reaches the fire'); await wait(() => game.world.disasters[0]?.hose, 'the world knows about the water'); await shot('fire-spray');
  await wait(() => !game.world.disasters.length, 'water puts the fire out'); await p.keyboard.up('e'); ok(await p.evaluate(() => !game.world.blasts.length), 'it never exploded'); await p.evaluate(() => game.walk(false)); await wait(() => !document.body.classList.contains('field'), 'back to the blueprint');
}
if (want('crew')) {
  await fresh(); const cash = await p.evaluate(u => { game.ignite(game.world, eval(u)); return game.world.cash; }, unit); await alert('Send the fire crew'); ok(await p.evaluate(c => c - game.world.cash > 100, cash), 'the crew costs money');
  await wait(() => /Fire crew is spraying/.test(document.querySelector('#alerts').textContent), 'the crew arrives'); await shot('crew'); await wait(() => !game.world.disasters.length, 'the crew puts it out');
}
if (want('blast')) {
  await fresh(); await p.evaluate(u => { const d = game.ignite(game.world, eval(u)); d.heat = 0.9; d.boom = 0.98; }, unit); await wait(() => game.world.blasts.length, 'an unattended fire explodes'); await p.waitForTimeout(700); await shot('blast');
  ok(await p.evaluate(u => eval(u).damage === 1, unit), 'the unit is wrecked'); await p.evaluate(() => { for (const d of game.world.disasters) d.heat = 1e-6, d.hose = true; }); await alert('Repair'); await wait(() => /Drones are repairing/.test(document.querySelector('#alerts').textContent), 'drones start');
  await p.evaluate(() => game.run(0.6)); await p.waitForTimeout(400); await shot('rebuild'); await p.evaluate(() => game.run(1.5)); await wait(() => game.world.machines.every(m => !m.damage), 'the unit is rebuilt');
}
if (want('plant')) { // The firewater monitors that already stand around the plant also put fires out.
  await p.evaluate(() => { game.start('complex'); game.run(1); game.world.hazards = false; }); await p.evaluate(() => game.walk(true)); await wait(() => game.field?.layout && document.body.classList.contains('field'), 'on site');
  ok(await p.evaluate(() => game.world.machines.every(m => { const w = game.world, d = game.ignite(w, m); if (!d) return true; const q = game.field.fx.post(w, d), v = q && q.nozzle.clone().set(Math.sin(q.yaw), 0.25, Math.cos(q.yaw)).normalize().multiplyScalar(33), hit = q && game.field.fx.reach(w, q.nozzle, v); w.disasters = []; m.damage = 0; return hit === d.id; })), 'every unit has a monitor that can reach it');
  const found = await p.evaluate(() => { const f = game.field, w = game.world; let best = null; for (const i of f.layout.items) if (i.name === 'monitor') for (const m of w.machines) { if (['terminal', 'dock', 'flare', 'tank'].includes(m.type)) continue; const x = (m.x + 2) * 8, z = (m.y + 2) * 8, d = Math.hypot(x - i.x, z - i.z); if (!best || d < best.d) best = { i, m, x, z, d }; } if (!best || best.d > 45) return false; game.ignite(w, best.m); const b = f.body; b.x = best.i.x; b.z = best.i.z; b.y = 0; b.climbing = null; b.settle(f.site); b.yaw = Math.atan2(best.i.x - best.x, best.i.z - best.z); b.pitch = 0; return true; }); ok(found, 'a monitor stands near a unit');
  await wait(() => game.field.usable()?.kind === 'monitor', 'the plant monitor is offered'); await p.keyboard.press('e'); await wait(() => game.world.disasters[0]?.hose, 'its water reaches the fire'); await shot('plant-monitor'); await wait(() => !game.world.disasters.length, 'it puts the fire out'); await p.evaluate(() => game.walk(false)); await wait(() => !document.body.classList.contains('field'), 'back to the blueprint');
}
if (want('kinds')) for (const site of [false, true]) {
  await p.evaluate(() => { game.start('complex'); game.run(1); game.world.hazards = false; }); if (site) { await p.evaluate(() => game.walk(true)); await wait(() => game.field && document.body.classList.contains('field'), 'on site'); }
  await p.evaluate(() => { const w = game.world, on = w.links.filter(l => l.flow > 2 && l.path.length > 5); game.rupture(w, on[0], undefined, 'jet'); game.ignite(w, w.machines.find(m => m.type === 'sulfur'), 'gas'); w.instant = w.sandbox = true; let t; for (let y = 48; y > 2 && !t; y--) for (let x = 4; x < 86 && !t; x++) { const r = w.build('tank', x, y); if (typeof r !== 'string') t = r; } w.instant = w.sandbox = false; t.ins[0].m = t.outs[0].m = on[0].sample.map(v => v * 100); const d = game.ignite(w, t); d.heat = 0.9; d.boom = 0.98; });
  await wait(() => game.world.blasts.some(b => b.kind === 'boilover'), 'a burning tank boils over'); await p.waitForTimeout(900); await shot(site ? 'kinds-site' : 'kinds-blueprint'); ok(!errors.length, `every kind draws ${site ? 'on site' : 'in the blueprint'}`);
}
ok(!errors.length, 'page errors'); await b.close(); console.log('PASS', only ?? '');
