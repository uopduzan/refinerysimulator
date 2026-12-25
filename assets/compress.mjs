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
// People and vehicles: keep every triangle, but round each number to what can be seen, and drop surface positions where no pattern uses them.
function trim(node, person) {
  const p = node.getMesh().listPrimitives()[0], s = node.getScale()[0] * 8, step = 2 ** Math.floor(Math.log2((person ? 0.0007 : 0.0014) / s)), get = n => [p.getAttribute(n), p.getAttribute(n).getArray()], round = (n, k, top) => { const [at, a] = get(n); for (let i = 0; i < a.length; i++) a[i] = Math.max(-top, Math.min(top, Math.round(a[i] / k) * k)); at.setArray(a); };
  round('POSITION', Math.max(1, step), 65535); round('NORMAL', person ? 4 : 1, 127); /* Paint is shiny, so it shows the smallest step. */ round('COLOR_0', 5, 255); // A door gap is dark, but a large flat panel beside it is not: without this the shade smears across the whole door.
  const ix = p.getIndices().getArray(), P = get('POSITION')[1], long = new Float32Array(P.length / 3); for (let t = 0; t < ix.length; t += 3) { let m = 0; for (let e = 0; e < 3; e++) { const a = ix[t + e] * 3, b = ix[t + ((e + 1) % 3)] * 3; m = Math.max(m, Math.hypot(P[a] - P[b], P[a + 1] - P[b + 1], P[a + 2] - P[b + 2]) * s); } for (let e = 0; e < 3; e++) long[ix[t + e]] = Math.max(long[ix[t + e]], m); }
  const [sa, surf] = get('_SURF'), [ua, uv] = get('TEXCOORD_0'); for (let i = 0; i < surf.length / 3; i++) { if (surf[i * 3 + 2] === 21) surf[i * 3] = 190 + surf[i * 3] * 0.25; /* Hard hats are thin, and the bake finds the inside. */ if (surf[i * 3 + 2] === 25) { const k = Math.min(1, Math.max(0, (long[i] - 0.05) / 0.09)); surf[i * 3] += (242 - surf[i * 3]) * k * (surf[i * 3] < 242 ? 1 : 0); } surf[i * 3] = Math.min(255, Math.round(surf[i * 3] / 12) * 12); surf[i * 3 + 1] = Math.min(255, Math.round(surf[i * 3 + 1] / 32) * 32); if (surf[i * 3 + 2] > 14) uv[i * 2] = uv[i * 2 + 1] = 0; } sa.setArray(surf); ua.setArray(uv);
  const [wa, w] = get('WEIGHTS_0'); for (let i = 0; i < w.length; i += 4) { let sum = 0; for (let j = 1; j < 4; j++) { const k = Math.min(255 - sum, Math.round(w[i + j] / 8) * 8); w[i + j] = k; sum += k; } w[i] = 255 - sum; } wa.setArray(w);
}
mkdirSync(here + OUT, { recursive: true });
for (const f of readdirSync(here + SRC).filter(f => f.endsWith('.glb') && (process.argv.length < 3 || process.argv.includes(f.slice(0, -4))))) {
  const doc = await io.read(here + SRC + f), done = new Set();
  if (process.env.OUT === 'scenery' && SLIM.has(f.slice(0, -4))) console.log(f, doc.getRoot().listNodes().map(slim).join(', '));
  if (process.env.OUT === 'rigs') doc.getRoot().listNodes().forEach(n => n.getMesh() && trim(n, f.startsWith('worker')));
  // Reorder so the GPU reuses vertices and neighbouring data compresses well.
  for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    const ix = p.getIndices(); if (done.has(ix)) continue; done.add(ix);
    const [remap, n] = MeshoptEncoder.reorderMesh(new Uint32Array(ix.getArray()), true, true), a = ix.getArray().map(i => remap[i]); ix.setArray(new Uint32Array(a));
    for (const s of p.listSemantics()) { const at = p.getAttribute(s), k = at.getElementSize(), src = at.getArray(), dst = new src.constructor(n * k); for (let i = 0; i < remap.length; i++) if (remap[i] !== 0xffffffff) for (let j = 0; j < k; j++) dst[remap[i] * k + j] = src[i * k + j]; at.setArray(dst); }
  }
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  const z = gzipSync(await io.writeBinary(doc), { level: 9 }); writeFileSync(here + OUT + f + 'z', z); console.log(f, (statSync(here + SRC + f).size / 1e6).toFixed(1), '->', (z.length / 1e6).toFixed(2), 'MB');
}
