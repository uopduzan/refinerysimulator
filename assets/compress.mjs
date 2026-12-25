// Compress assets/build/*.glb into assets/models/*.glbz (meshopt, then gzip). Run: npm run models [-- unit names]
import { readFileSync, readdirSync, mkdirSync, statSync, writeFileSync } from 'fs';
import { gzipSync } from 'zlib';
import { NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const here = new URL('.', import.meta.url).pathname, io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const SRC = (process.env.SRC ?? 'build') + '/', OUT = (process.env.OUT ?? 'models') + '/';
// Equipment is repeated many times over the site, so it also loses detail too small to see: at most this many metres off, at each detail level.
const SLIM = new Set([...readFileSync(here + '../src/field/equipment.ts', 'utf8').matchAll(/ e\('(\w+)'/g)].map(m => m[1])), ERR = [0.012, 0.03, 0.08], FAR = 3500;
function slim(node, level) {
  const p = node.getMesh().listPrimitives()[0], pos = p.getAttribute('POSITION').getArray(), nor = p.getAttribute('NORMAL').getArray(), n = pos.length / 3, s = node.getScale()[0] * 8, P = Float32Array.from(pos, v => v * s), A = Float32Array.from(nor, v => v / 127), W = [0.02, 0.02, 0.02], ix = p.getIndices(), from = new Uint32Array(ix.getArray());
  let [out] = MeshoptSimplifier.simplifyWithAttributes(from, P, 3, A, 3, W, null, 0, ERR[level], ['ErrorAbsolute', 'Prune']);
  if (level === 2) for (let e = 0.12; out.length / 3 > FAR && e < 1; e *= 1.3) [out] = MeshoptSimplifier.simplifyWithAttributes(from, P, 3, A, 3, W, null, FAR * 3, e, ['ErrorAbsolute', 'Prune']);
  // Round to what can be seen (4 mm, 1 cm of surface pattern, 32 steps of shading): repeated numbers compress far better.
  const round = (name, step, top) => { const at = p.getAttribute(name), a = at.getArray(); for (let i = 0; i < a.length; i++) a[i] = Math.min(top, Math.round(a[i] / step) * step); at.setArray(a); };
  round('POSITION', 2 ** Math.floor(Math.log2(0.004 / s)), 65535); round('TEXCOORD_0', 4, 65535); const surf = p.getAttribute('_SURF').getArray(); for (let i = 0; i < surf.length; i += 3) surf[i] = Math.min(255, Math.round(surf[i] / 8) * 8); p.getAttribute('_SURF').setArray(surf);
  ix.setArray(out); return `${from.length / 3} -> ${out.length / 3}`;
}
mkdirSync(here + OUT, { recursive: true });
for (const f of readdirSync(here + SRC).filter(f => f.endsWith('.glb') && (process.argv.length < 3 || process.argv.includes(f.slice(0, -4))))) {
  const doc = await io.read(here + SRC + f), done = new Set();
  if (process.env.OUT === 'scenery' && SLIM.has(f.slice(0, -4))) console.log(f, doc.getRoot().listNodes().map(slim).join(', '));
  // Reorder so the GPU reuses vertices and neighbouring data compresses well.
  for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    const ix = p.getIndices(); if (done.has(ix)) continue; done.add(ix);
    const [remap, n] = MeshoptEncoder.reorderMesh(new Uint32Array(ix.getArray()), true, true), a = ix.getArray().map(i => remap[i]); ix.setArray(new Uint32Array(a));
    for (const s of p.listSemantics()) { const at = p.getAttribute(s), k = at.getElementSize(), src = at.getArray(), dst = new src.constructor(n * k); for (let i = 0; i < remap.length; i++) if (remap[i] !== 0xffffffff) for (let j = 0; j < k; j++) dst[remap[i] * k + j] = src[i * k + j]; at.setArray(dst); }
  }
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const z = gzipSync(await io.writeBinary(doc), { level: 9 }); writeFileSync(here + OUT + f + 'z', z); console.log(f, (statSync(here + SRC + f).size / 1e6).toFixed(1), '->', (z.length / 1e6).toFixed(2), 'MB');
}
