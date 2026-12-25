// Photographs the unit viewer. Run: npm run build:viewer && node tests/browser/viewer.mjs <folder> [shot names]
import { createRequire } from 'module';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const [out, ...only] = process.argv.slice(2), shots = { whole: [0, 10, 0], game: [1, 10, 0], furnace: [2, 11, 0], pumps: [3, 11, 0], night: [0, 22, 0], rain: [3, 16, 100], far: [1, 10, 0, 2], top: [0, 10, 0, 0, [-3, 6.9, 5], [0.3, 5.2, -0.6]] };
const b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1280, height: 800 } }), errors = [];
p.on('pageerror', e => errors.push(e.message)); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && errors.push(m.text()));
await p.goto(new URL('../../dist-viewer/viewer.html', import.meta.url).href); await p.waitForFunction(() => window.viewer, null, { timeout: 30000 }).catch(() => {});
for (const [n, [view, hour, wet, lod = 0, pos, at]] of Object.entries(shots)) {
  if (only.length && !only.includes(n)) continue;
  await p.evaluate(([view, hour, wet, lod, pos, at]) => { viewer.look(view); viewer.lod(lod); viewer.set(hour, wet); if (pos) { viewer.orbit.target.set(...at); viewer.cam.position.set(...pos); } }, [view, hour, wet, lod, pos, at]);
  await p.waitForTimeout(900); await p.screenshot({ path: `${out}/${n}.png`, timeout: 60000 });
}
await b.close(); if (errors.length) { console.error('FAIL', [...new Set(errors)].join('\n').slice(0, 3000)); process.exit(1); } console.log('PASS');
