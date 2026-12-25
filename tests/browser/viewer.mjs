// Photographs units, reading assets/models directly so a rebuilt model needs no new viewer build.
// Run once: npm run build:viewer. Then: node tests/browser/viewer.mjs <folder> <unit> [shots...]
// A shot is whole, game, ground, behind, night, rain, medium, far, or a camera: x,y,z:tx,ty,tz in metres (x east, y north, z up).
import { createRequire } from 'module'; import { existsSync, readFileSync } from 'fs'; import { createServer } from 'http';
let pw; for (const base of [import.meta.url, '/opt/node22/lib/node_modules/']) { try { pw = createRequire(base)('playwright'); break; } catch { /* try the next place */ } }
const [out, type, ...want] = process.argv.slice(2), named = { whole: [0, 10], game: [1, 10], ground: [2, 11], behind: [3, 14], night: [0, 22], rain: [2, 16, 100], medium: [1, 10, 0, 1], far: [1, 10, 0, 2] };
const b = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1000, height: 800 } }), errors = [];
p.on('pageerror', e => errors.push(e.message)); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && errors.push(m.text()));
const root = new URL('../../dist-viewer', import.meta.url).pathname, server = createServer((q, a) => { try { const f = readFileSync(root + q.url.split('?')[0]); a.setHeader('Content-Type', q.url.endsWith('.html') ? 'text/html' : 'application/octet-stream'); a.end(f); } catch { a.statusCode = q.url === '/favicon.ico' ? 204 : 404; a.end(); } }); await new Promise(f => server.listen(0, f));
await p.goto(`http://localhost:${server.address().port}/viewer.html`); await p.waitForFunction(() => window.viewer, null, { timeout: 40000 }); await p.addStyleTag({ content: '#bar{display:none}' }); await p.evaluate(() => dispatchEvent(new Event('resize')));
await p.evaluate(([t, f]) => viewer.load(t, f), [type, readFileSync(new URL(`../../assets/${existsSync(new URL(`../../assets/models/${type}.glbz`, import.meta.url)) ? 'models' : 'scenery'}/${type}.glbz`, import.meta.url)).toString('base64')]);
let n = 0; for (const s of want.length ? want : ['whole', 'game', 'ground']) {
  const [view, hour, wet = 0, lod = 0] = named[s] ?? [0, 10], free = named[s] ? null : s.split(':').map(v => { const [x, y, z] = v.split(',').map(Number); return [x / 8, z / 8, -y / 8]; });
  await p.evaluate(([view, hour, wet, lod, free]) => { viewer.look(view); viewer.lod(lod); viewer.set(hour, wet); if (free) { viewer.orbit.target.set(...free[1]); viewer.cam.position.set(...free[0]); } }, [view, hour, wet, lod, free]);
  await p.waitForTimeout(700); await p.screenshot({ path: `${out}/${type}-${named[s] ? s : 'cam' + ++n}.png`, timeout: 60000 });
}
await b.close(); server.close(); if (errors.length) { console.error('FAIL', [...new Set(errors)].join('\n').slice(0, 3000)); process.exit(1); } console.log('PASS', type);
