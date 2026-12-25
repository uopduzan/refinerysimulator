import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
// `--mode viewer` builds the model viewer to dist-viewer/viewer.html instead of the game.
export default defineConfig(({ mode }) => ({ base: './', assetsInclude: ['**/*.glbz'], plugins: [viteSingleFile()], build: { target: 'es2022', assetsInlineLimit: 1e8, chunkSizeWarningLimit: 40000, ...(mode === 'viewer' ? { outDir: 'dist-viewer', rollupOptions: { input: 'viewer.html' } } : {}) }, test: { exclude: ['node_modules/**', 'tests/browser/**', 'prototypes/**'] } }) as any);
