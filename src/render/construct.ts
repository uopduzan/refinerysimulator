/** Units are printed from the ground up by drones: a hologram shows the plan, and solid equipment rises through it. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { shared } from './shaders';

/** Hide everything above a height, and make the newest layer glow. Works on top of any other shader change. */
export function printable(m: THREE.MeshStandardMaterial, scale: number) {
  const uPrint = { value: 1e9 }, before = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => {
    before.call(m, s, r); s.uniforms.uPrint = uPrint; s.uniforms.uPrintTime = shared.uTime;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vPrint;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPrint=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vPrint; uniform float uPrint,uPrintTime;').replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif(vPrint.y>uPrint) discard;')
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\nfloat hot=smoothstep(uPrint-${(0.32 * scale).toFixed(2)},uPrint,vPrint.y); totalEmissiveRadiance+=mix(vec3(1.,.35,.08),vec3(.5,.95,1.),hot*hot)*hot*hot*(1.8+.5*sin(uPrintTime*30.+vPrint.x*9./${scale.toFixed(1)}));`);
  };
  m.customProgramCacheKey = () => `print${scale}${before.toString().length}`; return uPrint;
}
const hologram = (scale: number) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime: shared.uTime, uPrint: { value: 0 } },
  vertexShader: `varying vec3 vP,vN,vV; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; vN=normalize(mat3(modelMatrix)*normal); vV=normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform float uTime,uPrint; varying vec3 vP,vN,vV; void main(){ if(vP.y<uPrint) discard; float s=${(6 / scale).toFixed(2)}; float rim=pow(1.-abs(dot(normalize(vN),normalize(vV))),1.6); float line=smoothstep(.72,1.,sin(vP.y*s*6.-uTime*3.)); float sweep=smoothstep(.93,1.,fract(vP.y*s*.05-uTime*.25)); gl_FragColor=vec4(vec3(.16,.62,1.)*(rim*.42+line*.09+sweep*.35+.035),1.); }` });
const deckMat = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uTime: shared.uTime, uSize: { value: new THREE.Vector2(1, 1) } },
  vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform float uTime; uniform vec2 uSize; varying vec2 vU; void main(){ vec2 p=vU*uSize; vec2 g=abs(fract(p*2.)-.5); float grid=smoothstep(.46,.5,max(g.x,g.y)); vec2 e=min(vU,1.-vU)*uSize; float edge=smoothstep(.09,.0,min(e.x,e.y)); float bar=smoothstep(.12,.0,abs(vU.x-abs(fract(uTime*.31)*2.-1.))*uSize.x); gl_FragColor=vec4(vec3(.25,.8,1.)*(grid*.16+edge*.9+bar*.55),1.); }` });
let droneGeo: THREE.BufferGeometry | undefined, rotorGeo: THREE.BufferGeometry | undefined;
function drone() {
  droneGeo ??= mergeGeometries([new THREE.SphereGeometry(0.2, 14, 10).scale(1.25, 0.6, 1), new THREE.BoxGeometry(1, 0.04, 0.07).rotateY(0.785), new THREE.BoxGeometry(1, 0.04, 0.07).rotateY(-0.785), new THREE.ConeGeometry(0.07, 0.2, 10).rotateX(Math.PI).translate(0, -0.18, 0)])!;
  rotorGeo ??= mergeGeometries([0, 1, 2, 3].map(i => new THREE.CylinderGeometry(0.2, 0.2, 0.012, 18).translate(Math.cos(i * 1.571 + 0.785) * 0.5, 0.06, Math.sin(i * 1.571 + 0.785) * 0.5)))!;
  const g = new THREE.Group(); g.add(new THREE.Mesh(droneGeo, new THREE.MeshStandardMaterial({ color: '#f0ede2', roughness: 0.4, metalness: 0.3, emissive: '#1b4d63' })), new THREE.Mesh(rotorGeo, new THREE.MeshBasicMaterial({ color: '#bfe8ff', transparent: true, opacity: 0.35, depthWrite: false }))); return g;
}
export class Construction {
  group = new THREE.Group(); private holo: THREE.ShaderMaterial; private deck: THREE.Mesh; private drones: { body: THREE.Group; beam: THREE.Mesh; spark: THREE.Mesh; seed: number }[] = []; private top: number; light: THREE.Vector3 = new THREE.Vector3();
  constructor(private geo: THREE.BufferGeometry, private w: number, private d: number, private scale: number, private print: { value: number }) {
    geo.computeBoundingBox(); this.top = geo.boundingBox!.max.y + 0.05 * scale; this.holo = hologram(scale); const holo = new THREE.Mesh(geo, this.holo); holo.renderOrder = 3; const dm = deckMat(); dm.uniforms.uSize.value.set((w / scale) * 1.1, (d / scale) * 1.1);
    this.deck = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.04, d * 1.04).rotateX(-Math.PI / 2), dm); this.deck.renderOrder = 4; this.group.add(holo, this.deck);
    const beamMat = new THREE.MeshBasicMaterial({ color: '#35c9ff', transparent: true, opacity: 0.85, depthWrite: false }), sparkMat = new THREE.MeshBasicMaterial({ color: '#fff1c8' }), size = scale > 1 ? 1.5 : 0.42;
    for (let i = 0; i < Math.min(6, 2 + Math.round((w * d) / (scale * scale) / 6)); i++) { const body = drone(); body.scale.setScalar(size); const beam = new THREE.Mesh(new THREE.CylinderGeometry(scale > 1 ? 0.016 : 0.012, scale > 1 ? 0.05 : 0.03, 1, 8).translate(0, 0.5, 0), beamMat), spark = new THREE.Mesh(new THREE.OctahedronGeometry(0.05 * scale), sparkMat); this.group.add(body, beam, spark); this.drones.push({ body, beam, spark, seed: i * 1.7 + 0.4 }); }
  }
  update(built: number, t: number, moving: boolean) {
    const y = -0.02 * this.scale + (this.top + 0.02 * this.scale) * built; this.print.value = y; this.holo.uniforms.uPrint.value = y; this.deck.position.y = y; const n = this.drones.length, up = new THREE.Vector3(0, 1, 0);
    this.drones.forEach((q, i) => {
      const a = (i / n) * Math.PI * 2 + t * 0.22, bob = Math.sin(t * 1.7 + q.seed * 3) * 0.12 * this.scale, from = q.body.position.set(Math.cos(a) * this.w * 0.68, y + 0.75 * this.scale + bob, Math.sin(a) * this.d * 0.68);
      const to = new THREE.Vector3(Math.sin(t * 0.9 + q.seed * 5) * this.w * 0.42, y, Math.sin(t * 1.23 + q.seed * 9) * this.d * 0.42), dir = from.clone().sub(to), len = dir.length();
      q.body.rotation.y = -a; q.body.children[1].rotation.y = 0; q.beam.position.copy(to); q.beam.quaternion.setFromUnitVectors(up, dir.normalize()); q.beam.scale.set(1, len, 1); q.beam.visible = q.spark.visible = moving; q.spark.position.copy(to); q.spark.scale.setScalar(0.6 + 0.9 * Math.abs(Math.sin(t * 23 + q.seed * 7))); q.spark.rotation.set(t * 9, t * 7, 0);
    }); this.light.set(0, y + 0.3 * this.scale, 0);
  }
  dispose() { this.deck.geometry.dispose(); for (const q of this.drones) { q.beam.geometry.dispose(); q.spark.geometry.dispose(); } }
}
