// Put the models beside the built viewer as plain .glb files, so the page opens at once and fetches only what is looked at.
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'fs'; import { gunzipSync } from 'zlib';
const here = new URL('.', import.meta.url).pathname, out = here + '../dist-viewer/models/', equipment = [...readFileSync(here + '../src/field/equipment.ts', 'utf8').matchAll(/ e\('(\w+)'/g)].map(m => m[1]);
rmSync(out, { recursive: true, force: true }); mkdirSync(out, { recursive: true }); let n = 0;
for (const f of [...readdirSync(here + 'models').filter(f => f.endsWith('.glbz')).map(f => 'models/' + f), ...equipment.map(e => `scenery/${e}.glbz`)]) { const b = gunzipSync(readFileSync(here + f)); n += b.length; writeFileSync(out + f.split('/')[1].slice(0, -1), b); }
console.log(`models: ${(n / 1e6).toFixed(1)} MB`);
