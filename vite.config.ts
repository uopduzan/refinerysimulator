import { readFileSync, readdirSync } from 'node:fs';
import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
/** People and vehicles go in a second file beside index.html, dist/rigs.js, so neither file gets too large for a host. */
const rigs = () => ({ name: 'rigs', generateBundle(this: any) { const dir = 'assets/rigs/', all = Object.fromEntries(readdirSync(dir).filter(f => f.endsWith('.glbz')).map(f => [f.slice(0, -5), readFileSync(dir + f).toString('base64')])); this.emitFile({ type: 'asset', fileName: 'rigs.js', source: `window.RIGS=${JSON.stringify(all)};` }); } });
// `--mode viewer` builds the model viewer to dist-viewer/viewer.html instead of the game.
export default defineConfig(({ mode }) => ({ base: './', assetsInclude: ['**/*.glbz'], plugins: [viteSingleFile(), ...(mode === 'viewer' ? [] : [rigs()])], build: { target: 'es2022', assetsInlineLimit: 1e8, chunkSizeWarningLimit: 40000, ...(mode === 'viewer' ? { outDir: 'dist-viewer', rollupOptions: { input: 'viewer.html' } } : {}) }, test: { exclude: ['node_modules/**', 'tests/browser/**', 'prototypes/**'] } }) as any);
