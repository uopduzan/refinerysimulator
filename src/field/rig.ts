/** People and vehicles with moving parts. The shapes are made in Blender (assets/blender/rigs.py); each point follows one or more bones. */
import * as THREE from 'three';
import { bytes, readHero } from '../render/hero';
import type { Model } from '../render/models';
import { TILE } from './asset';
import type { Bones } from './motion';
import { INFO, Tints, props, sceneryMaterial, tint } from './scenery';

export interface RigData { model: Model; bones: Bones; /** In metres, with the window glass as a second group. */ lods: THREE.BufferGeometry[]; glass: boolean }
export const rigs = new Map<string, RigData>();
/** The built game keeps these models in a second file, rigs.js. While developing they are read one by one. */
export async function loadRigs() {
  let list: [string, string][]; if (import.meta.env.DEV) list = Object.entries(import.meta.glob<string>('../../assets/rigs/*.glbz', { query: '?url', import: 'default', eager: true })).map(([p, url]) => [p.slice(p.lastIndexOf('/') + 1, -5), url]);
  else { await new Promise<void>((ok, no) => { const s = document.createElement('script'); s.src = 'rigs.js'; s.onload = () => ok(); s.onerror = () => no(new Error('rigs.js is missing. It must sit next to index.html.')); document.head.append(s); }); const w = window as unknown as { RIGS?: Record<string, string> }; list = Object.entries(w.RIGS!).map(([n, b]) => [n, 'data:,' + b]); delete w.RIGS; }
  await Promise.all(list.map(async ([n, url]) => addRig(n, await readHero(await bytes(url)))));
}
export function skeletonOf(m: Model): Bones { return { names: m.bones!.map(b => b[0]), parent: m.bones!.map(b => b[1]), at: m.bones!.map(b => new THREE.Vector3(...b[2]).multiplyScalar(TILE)) }; }
export function addRig(name: string, model: Model) {
  let glass = false; const lods = model.lods!.map(src => {
    const p = src.attributes.position.array, a = new Float32Array(p.length), g = new THREE.BufferGeometry(), surf = src.attributes.surf, ix = src.index!.array, solid: number[] = [], pane: number[] = []; for (let i = 0; i < p.length; i++) a[i] = p[i] * TILE; g.setAttribute('position', new THREE.BufferAttribute(a, 3)); for (const n of ['normal', 'uv', 'color', 'surf', 'skinIndex', 'skinWeight']) g.setAttribute(n, src.attributes[n]);
    for (let i = 0; i < ix.length; i += 3) (surf.getZ(ix[i]) === 30 ? pane : solid).push(ix[i], ix[i + 1], ix[i + 2]); const all = new Uint32Array(solid.length + pane.length); all.set(solid); all.set(pane, solid.length); g.setIndex(new THREE.BufferAttribute(all, 1)); g.addGroup(0, solid.length, 0); if (pane.length) { glass = true; g.addGroup(solid.length, pane.length, 1); } return g;
  });
  rigs.set(name, { model, bones: skeletonOf(model), lods, glass }); if (!name.startsWith('worker')) { props.set(name, model); const b = model.lods![0].boundingBox!; INFO[name] = { w: (b.max.x - b.min.x) * TILE, d: (b.max.z - b.min.z) * TILE, solid: true, ladders: [] }; }
}

/** Thin window glass: see the driver through it, with the sky on top. */
const GLASS = new THREE.MeshStandardMaterial({ color: '#0b1412', roughness: 0.03, metalness: 0, transparent: true, opacity: 0.34, depthWrite: false, envMapIntensity: 1.6 });
/** One moving person or vehicle in the scene. */
export class Rig {
  root = new THREE.Group(); bones: THREE.Bone[]; by: Record<string, THREE.Bone> = {}; tints: Tints; private meshes: THREE.SkinnedMesh[]; lod = -1;
  constructor(public data: RigData, colors: string[] = []) {
    this.tints = tint(...colors); const { bones } = data, h = sceneryMaterial({ ...data.model, lamps: [] }, 'pickup', this.tints), base = h.material.onBeforeCompile;
    h.material.onBeforeCompile = (s, r) => { base.call(h.material, s, r); if (!s.vertexShader.includes('vP=position*8.;')) throw new Error('The unit shader changed'); s.vertexShader = s.vertexShader.replace('vP=position*8.;', 'vP=position;'); }; h.material.customProgramCacheKey = () => 'rig';
    this.bones = bones.names.map((n, i) => { const b = new THREE.Bone(); b.position.copy(bones.at[i]); if (bones.parent[i] >= 0) { b.position.sub(bones.at[bones.parent[i]]); this.bone(bones.parent[i]).add(b); } else this.root.add(b); this.by[n] = b; this.made.push(b); return b; });
    const sk = new THREE.Skeleton(this.bones, bones.at.map(p => new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z))), I = new THREE.Matrix4();
    this.meshes = data.lods.map(g => { const m = new THREE.SkinnedMesh(g, data.glass ? [h.material, GLASS] : h.material); m.bind(sk, I); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.visible = false; this.root.add(m); return m; }); this.show(0);
  }
  private made: THREE.Bone[] = []; private bone(i: number) { return this.made[i]; }
  /** Detail level, or -1 to hide. */
  show(lod: number) { if (lod === this.lod) return; this.lod = lod; this.meshes.forEach((m, i) => (m.visible = i === lod)); }
  shadow(on: boolean) { for (const m of this.meshes) m.castShadow = on; }
}
