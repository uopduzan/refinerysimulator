// Walks the site with real key presses. Run: npm run build && node tests/browser/walk.mjs [screenshot folder]
import { createRequire } from 'module';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const out = process.argv[2], b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1280, height: 760 } });
const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && errors.push(m.text()));
const detail = r => p.evaluate(r => game.scene.renderer.setPixelRatio(r), r), shot = async n => { if (!out) return; await detail(1); await p.waitForTimeout(900); await p.screenshot({ path: `${out}/${n}.png` }); await detail(0.2); };
const ok = (v, m) => { if (!v) { console.error('FAIL', m, errors); process.exit(1); } }, at = () => p.evaluate(() => { const b = game.field.body; return { x: b.x, y: b.y, z: b.z, yaw: b.yaw, climbing: !!b.climbing }; });
await p.goto(new URL('../../dist/index.html', import.meta.url).href); await p.waitForFunction(() => window.game); await detail(0.2); await p.click('text=New game'); await p.waitForTimeout(500); ok(await p.$('#build button.next[aria-label^="Crude terminal"]'), 'first hint lights the terminal button'); await shot('start');
await p.evaluate(() => { game.start('complex'); game.run(2); }); await p.keyboard.press('Tab'); await p.waitForFunction(() => document.body.classList.contains('field')); await p.waitForTimeout(400);
const a = await at(); await p.keyboard.down('w'); await p.waitForTimeout(900); await p.keyboard.up('w'); const c = await at(); ok(c.z < a.z - 1, 'W walks forward');
await p.mouse.move(600, 400); await p.mouse.down(); await p.waitForTimeout(300);
// Headless Chromium reports false jumps while the mouse is captured, so send the movement a real mouse would.
await p.evaluate(() => { for (let i = 0; i < 5; i++) document.querySelector('canvas').dispatchEvent(new PointerEvent('pointermove', { movementX: 40, clientX: 640 + i * 40, clientY: 400, bubbles: true })); }); await p.mouse.up(); ok(Math.abs((await at()).yaw - c.yaw) > 0.05, 'mouse turns the view');
await p.evaluate(() => { const l = game.field.site.ladders.reduce((a, l) => l.y1 > a.y1 ? l : a), b = game.field.body; b.x = l.x; b.z = l.z + 1; b.y = 0; b.yaw = 0; }); await p.keyboard.press('e'); await p.keyboard.down('w'); await p.waitForTimeout(1200); await p.keyboard.up('w'); const d = await at(); ok(d.climbing && d.y > 1, 'E and W climb the ladder'); await shot('climb');
await p.evaluate(() => { game.field.spawn(game.world, game.world.machines.find(m => m.type === 'cdu')); game.field.body.z += 14; }); await p.waitForTimeout(400); await p.keyboard.press('e'); await p.waitForTimeout(400); ok(await p.isVisible('#side'), 'E opens controls on site'); await shot('controls');
const before = await p.evaluate(() => game.world.day); await p.waitForTimeout(500); ok(await p.evaluate(() => game.world.day) > before, 'the plant keeps running while you walk');
await p.evaluate(() => { game.select(null); game.field.third = true; }); await p.keyboard.press('v'); await shot('fieldxray'); await p.keyboard.press('v');
await p.keyboard.press('Tab'); await p.waitForFunction(() => !document.body.classList.contains('field')); ok(await p.isVisible('#build'), 'Tab returns to the blueprint'); ok(!errors.length, 'page errors'); await b.close(); console.log('PASS');
