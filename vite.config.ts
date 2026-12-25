import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
export default defineConfig({ base: './', plugins: [viteSingleFile()], build: { target: 'es2022', assetsInlineLimit: 1e8, chunkSizeWarningLimit: 4000 }, test: { exclude: ['node_modules/**', 'tests/browser/**', 'prototypes/**'] } } as any);
