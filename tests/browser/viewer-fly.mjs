// Free camera and equipment in the built viewer. Run: npm run build:viewer && node tests/browser/viewer-fly.mjs <folder> [desktop|phone|all]
import { createRequire } from 'module'; import { readFileSync } from 'fs'; import { createServer } from 'http';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const [out, mode = 'desktop'] = process.argv.slice(2), root = new URL('../../dist-viewer', import.meta.url).pathname, errors = [], fail = m => errors.push(m);
const server = createServer((q, a) => { try { const f = readFileSync(root + q.url.split('?')[0]); a.setHeader('Content-Type', q.url.endsWith('.html') ? 'text/html' : 'application/octet-stream'); a.end(f); } catch { a.statusCode = q.url === '/favicon.ico' ? 204 : 404; a.end(); } }); await new Promise(f => server.listen(0, f));
const phone = mode === 'phone', b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage(phone ? { viewport: { width: 390, height: 780 }, hasTouch: true, isMobile: true } : { viewport: { width: 1100, height: 700 } });
p.on('pageerror', e => fail(e.message)); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && fail(m.text()));
const shown = t => p.waitForFunction(t => window.viewer?.shown === t, t, { timeout: 90000 }), pos = () => p.evaluate(() => [...viewer.cam.position.toArray(), viewer.fly.yaw, viewer.fly.pitch]), shot = n => p.screenshot({ path: `${out}/${mode}-${n}.png`, timeout: 60000 });
const moved = (a, c, what) => { if (Math.hypot(...a.map((v, i) => v - c[i])) < 0.02) fail(`${what} did nothing`); };
await p.goto(`http://localhost:${server.address().port}/viewer.html${mode === 'all' ? '#everything' : '#amine'}`); await shown(mode === 'all' ? 'everything' : 'amine'); await p.waitForTimeout(800); await shot('orbit');
if (mode === 'all') {
  await p.evaluate(() => viewer.fly.start(viewer.cam.position.clone().set(0, 1.6, 14))); await p.waitForTimeout(1500); await shot('street');
  await p.evaluate(() => { viewer.fly.start(viewer.cam.position.clone().set(-14, 7, 20)); viewer.fly.yaw = -0.5; viewer.fly.pitch = -0.35; }); await p.waitForTimeout(1500); await shot('above');
} else {
  if (phone) await p.tap('#fly'); else await p.click('#fly'); await p.waitForTimeout(400); if (!await p.isVisible('#land') || await p.isVisible('#bar')) fail('free camera did not open'); await shot('fly');
  if (phone) {
    const cdp = await p.context().newCDPSession(p), drag = async (x, y, X, Y) => { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: X, y: Y }] }); await p.waitForTimeout(900); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); };
    let a = await pos(); await drag(80, 640, 80, 590); let c = await pos(); moved(a.slice(0, 3), c.slice(0, 3), 'the stick'); if (c[2] >= a[2]) fail('stick up should go forward'); await drag(300, 300, 240, 320); moved(c.slice(3), (await pos()).slice(3), 'dragging to look');
    a = await pos(); const q = await (await p.$('#up')).boundingBox(); await drag(q.x + 20, q.y + 20, q.x + 21, q.y + 20); if ((await pos())[1] <= a[1]) fail('Up did not go up');
  } else {
    for (const [k, i, sign] of [['w', 2, -1], ['s', 2, 1], ['d', 0, 1], ['a', 0, -1], ['e', 1, 1], ['q', 1, -1]]) { const a = await pos(); await p.keyboard.down(k); await p.waitForTimeout(500); await p.keyboard.up(k); const c = await pos(); if ((c[i] - a[i]) * sign < 0.02) fail(`key ${k} moved ${c[i] - a[i]}`); await p.waitForTimeout(500); }
    // Playwright's own mouse sends false jumps while the pointer is captured, so send the moves a real mouse makes.
    const a = await pos(); if (!await p.evaluate(() => !!document.pointerLockElement)) fail('the mouse was not captured'); await p.evaluate(() => { const v = document.getElementById('view'); for (let i = 0; i < 10; i++) v.dispatchEvent(new PointerEvent('pointermove', { movementX: 12, movementY: 4 })); v.dispatchEvent(new PointerEvent('pointermove', { movementX: 900, movementY: -500 })); }); await p.waitForTimeout(300); const c = await pos(); if (Math.abs(c[3] - a[3] + 0.264) > 0.01 || Math.abs(c[4] - a[4] + 0.088) > 0.01) fail(`the mouse turned the camera by ${c[3] - a[3]}, ${c[4] - a[4]}`);
    // Without capture (some frames refuse it), dragging must turn the camera.
    await p.evaluate(() => { document.exitPointerLock(); document.getElementById('view').requestPointerLock = () => Promise.reject(new Error('refused')); }); await p.waitForTimeout(300); const d = await pos(); await p.mouse.move(500, 300); await p.mouse.down(); await p.mouse.move(440, 290, { steps: 4 }); await p.mouse.up(); const g = await pos(); if (Math.abs(g[3] - d[3] - 0.21) > 0.02) fail(`dragging turned the camera by ${g[3] - d[3]}`);
    if (!await p.isVisible('#seen')) fail('nothing is named');
  }
  await shot('moved'); const at = await pos(); if (phone) await p.tap('#land'); else await p.keyboard.press('Escape'); await p.waitForTimeout(500); if (!await p.isVisible('#bar')) fail('the panel did not come back'); moved([0], [(await pos())[2]], 'orbit'); if (Math.hypot(...at.slice(0, 3).map((v, i) => v - 0)) > 100) fail('flew away');
  await p.selectOption('#unit', 'coker'); await shown('coker'); await p.waitForTimeout(700); await shot('coker'); if (await p.evaluate(() => document.documentElement.scrollWidth > innerWidth)) fail('page is wider than the screen');
}
await b.close(); server.close(); if (errors.length) { console.error('FAIL', mode, [...new Set(errors)].join('\n').slice(0, 2500)); process.exit(1); } console.log('PASS', mode);
