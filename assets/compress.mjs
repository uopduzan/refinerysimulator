// Compress assets/build/*.glb into assets/models/ with meshopt. Run: npm run models
import { readdirSync, mkdirSync, statSync } from 'fs';
import { NodeIO } from '@gltf-transform/core';
import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const here = new URL('.', import.meta.url).pathname, io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
mkdirSync(here + 'models', { recursive: true });
for (const f of readdirSync(here + 'build').filter(f => f.endsWith('.glb'))) {
  const doc = await io.read(here + 'build/' + f), done = new Set();
  // Reorder so the GPU reuses vertices and neighbouring data compresses well.
  for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    const ix = p.getIndices(); if (done.has(ix)) continue; done.add(ix);
    const [remap, n] = MeshoptEncoder.reorderMesh(new Uint32Array(ix.getArray()), true, true), a = ix.getArray().map(i => remap[i]); ix.setArray(new Uint32Array(a));
    for (const s of p.listSemantics()) { const at = p.getAttribute(s), k = at.getElementSize(), src = at.getArray(), dst = new src.constructor(n * k); for (let i = 0; i < remap.length; i++) if (remap[i] !== 0xffffffff) for (let j = 0; j < k; j++) dst[remap[i] * k + j] = src[i * k + j]; at.setArray(dst); }
  }
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  await io.write(here + 'models/' + f, doc); console.log(f, (statSync(here + 'build/' + f).size / 1e6).toFixed(1), '->', (statSync(here + 'models/' + f).size / 1e6).toFixed(2), 'MB');
}
