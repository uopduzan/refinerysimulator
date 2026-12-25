// Plays the first goal with real mouse clicks. Run: npm run build && node tests/browser/play.mjs [screenshot folder]
import { createRequire } from 'module'; import { fileURLToPath } from 'url';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const out = process.argv[2], page0 = new URL('../../dist/index.html', import.meta.url).href;
const b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1440, height: 860 } });
const errors = []; p.on('pageerror', e => errors.push(e.message)); p.on('console', m => m.type() === 'error' && errors.push(m.text()));
// Software rendering is slow, so draw at low resolution except for screenshots.
const detail = r => p.evaluate(r => { game.scene.renderer.setPixelRatio(r); game.scene.renderer.shadowMap.autoUpdate = r === 1; }, r);
const shot = async n => { if (!out) return; await detail(1); await p.waitForTimeout(500); await p.screenshot({ path: `${out}/${n}.png` }); await detail(0.25); }, fail = m => { console.error('FAIL', m, errors); process.exit(1); };
await p.goto(page0); await p.waitForFunction(() => window.game, null, { timeout: 40000 }); await detail(0.25); await p.click('text=New game'); await p.click('button:has-text("Pause")');
const at = (x, y) => p.evaluate(([x, y]) => game.scene.project(x, 0, y), [x, y]);
const click = async (x, y) => { const s = await at(x, y); await p.mouse.move(s.x, s.y); await p.mouse.click(s.x, s.y); };
const place = async (name, x, y, w, h) => { const on = await p.$(`#build button.on[aria-label^="${name}"]`); if (!on) await p.click(`#build button[aria-label^="${name}"]`); const n = await p.evaluate(() => game.world.machines.length); await click(x + w / 2, y + h / 2); if (await p.evaluate(() => game.world.machines.length) !== n + 1) fail(`could not place ${name}`); };
await place('Crude terminal', 16, 25, 3, 3); await place('Crude unit', 23, 23, 4, 6);
for (const [x, y] of [[33, 15], [38, 19], [38, 23], [38, 27], [33, 31]]) await place('Sales dock', x, y, 3, 3);
await p.mouse.click(900, 600, { button: 'right' }); await place('Flare', 31, 11, 2, 2);
await shot('built');
const wire = async (from, op, to) => { const q = await p.evaluate(([f, o, t]) => { const w = game.world, ps = w.ports(), a = ps.find(p => p.out && p.machine === w.machines[f] && p.index === o), b = ps.find(p => !p.out && p.machine === w.machines[t] && p.index === 0); return [a.x, a.y, b.x, b.y, w.links.length]; }, [from, op, to]); await click(q[0] + 0.5, q[1] + 0.5); await click(q[2] + 0.5, q[3] + 0.5); if (await p.evaluate(() => game.world.links.length) !== q[4] + 1) fail(`could not pipe ${from}.${op} to ${to}: ` + await p.evaluate(() => document.getElementById('tip').textContent)); };
await wire(0, 0, 1); await wire(1, 0, 7); for (let i = 1; i < 6; i++) await wire(1, i, i + 1);
await p.click('button:has-text("8x")'); await p.waitForTimeout(6000); await shot('running');
const live = await p.evaluate(() => game.world.day); if (live < 0.4) fail(`time barely moves (${live})`);
await p.evaluate(() => { game.run(2); game.select(game.world.machines[4]); }); await p.waitForTimeout(700); await shot('dock');
const r = await p.evaluate(() => ({ goal: game.world.goal, cash: game.world.cash, rate: game.world.rate, levels: game.world.machines.map(m => `${m.type}: ${m.text}`), text: document.getElementById('side').innerText }));
if (r.goal < 1) fail('first goal not reached'); if (errors.length) fail('page errors');
await p.keyboard.press('Delete'); if (await p.evaluate(() => game.world.machines.length) !== 7) fail('delete key'); await p.click('text=Finances'); await p.waitForTimeout(300); await shot('finances');
await b.close(); console.log('PASS', JSON.stringify(r, null, 1));
