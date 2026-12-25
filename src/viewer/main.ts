/** Inspect the detailed units up close. Run: npm run viewer */
import './style.css';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { HeroMaterial, heroMaterial, heroes, loadHeroes, readHero, skyEnvironment, tankRoof } from '../render/hero';
import { sunlight } from '../render/light';
import { flameMaterial, plumeMaterial, shared } from '../render/shaders';
import type { Model } from '../render/models';
import { UNITS } from '../sim/units';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, canvas = $<HTMLCanvasElement>('view'), input = (id: string) => $<HTMLInputElement>(id);
await loadHeroes();
if (!heroes.size) { $('load').textContent = 'The models could not be loaded in this browser.'; throw new Error('models missing'); }
const r = new THREE.WebGLRenderer({ canvas, antialias: true });
r.setPixelRatio(Math.min(2, devicePixelRatio)); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 0.1, 300), orbit = new OrbitControls(cam, canvas), sun = new THREE.DirectionalLight(), hemi = new THREE.HemisphereLight(0xbfd2e6, 0x6b5438), sky = new THREE.Color();
scene.environment = skyEnvironment(r); scene.background = sky; scene.fog = new THREE.Fog(sky, 45, 130); orbit.enableDamping = true; orbit.maxPolarAngle = 1.54; orbit.minDistance = 0.8; orbit.maxDistance = 45;
sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.012; Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 60 }); scene.add(sun, hemi);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#8d7456', roughness: 1 })); ground.position.y = -0.004; ground.receiveShadow = true; scene.add(ground);
const body = new THREE.Mesh(), wire = new THREE.Mesh(undefined, new THREE.MeshBasicMaterial({ color: '#101418', wireframe: true, transparent: true, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -1 })); body.castShadow = body.receiveShadow = true; wire.visible = false;
const plume = new THREE.Points(new THREE.BufferGeometry(), plumeMaterial()), roof = new THREE.Mesh(tankRoof(), new THREE.MeshStandardMaterial({ color: '#e0a63c', roughness: 0.5, metalness: 0.2 })), flame = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 3.8).translate(0, 1.9, 0), flameMaterial());
plume.frustumCulled = false; roof.position.y = 1.15; roof.receiveShadow = true; scene.add(body, wire, plume, roof, flame);

let model: Model, hero: HeroMaterial, detail = 0, running = true, power = 1, view = 0;
const press = (id: string, i: number) => [...$(id).children].forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
/** Cameras are fitted to the unit, so every size of unit fills the picture. */
const VIEWS: [string, number, number, number][] = [['Whole unit', -31, 20, 1], ['Game view', 0, 55.4, 1.05], ['Ground', -38, 7, 0.55], ['Behind', 150, 24, 1]];
const look = (i: number) => {
  view = i; const [, turn, tilt, zoom] = VIEWS[i], b = model.lods![0].boundingBox!, s = b.getSize(new THREE.Vector3()).add(new THREE.Vector3(0, model.flare ? 2.6 : 0, 0)), a = THREE.MathUtils.degToRad(turn), e = THREE.MathUtils.degToRad(tilt), wide = Math.hypot(s.x, s.z), tall = s.y * Math.cos(e) + wide * Math.sin(e), t = Math.tan(THREE.MathUtils.degToRad(16)), d = Math.max(tall / 2 / t, wide / 2 / t / Math.max(0.45, cam.aspect * 0.72)) * 0.98 * zoom + (i === 2 ? wide * 0.3 : 0);
  orbit.target.set(0, i === 2 ? Math.min(1.1, s.y * 0.35) : s.y * 0.46, 0); cam.position.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(d).add(orbit.target); orbit.update(); press('views', i);
};
const lod = (i: number) => { detail = i; body.geometry = wire.geometry = model.lods![i]; $('stat').textContent = `${Math.round(model.lods![i].index!.count / 3).toLocaleString('en-US')} triangles, 1 draw call`; press('lods', i); };
const unit = (type: string) => {
  model = heroes.get(type)!; hero?.material.dispose(); hero = heroMaterial(model); body.material = hero.material; roof.visible = type === 'tank'; flame.visible = !!model.flare; if (model.flare) flame.position.set(...model.flare);
  const p: number[] = [], s: number[] = [], n = 26; for (const o of model.stacks) for (let i = 0; i < n; i++) { p.push(...o); s.push(i / n); } plume.geometry.dispose(); plume.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3)).setAttribute('aSeed', new THREE.Float32BufferAttribute(s, 1)).setAttribute('aPower', new THREE.Float32BufferAttribute(s.map(() => 0.8), 1)) as THREE.BufferGeometry;
  input('unit').value = type; lod(detail); wet(); look(view);
};
const button = (id: string, text: string, f: () => void) => { const b = document.createElement('button'); b.textContent = text; b.onclick = f; $(id).append(b); };
VIEWS.forEach(([t], i) => button('views', t, () => look(i))); ['Close', 'Medium', 'Far'].forEach((t, i) => button('lods', t, () => lod(i)));
for (const u of UNITS) if (heroes.has(u.type)) $('unit').append(new Option(u.name, u.type)); $('unit').onchange = () => unit(input('unit').value);
const light = () => { const h = +input('hour').value; $('hourOut').textContent = `${Math.floor(h) % 24}:${String(Math.round((h % 1) * 60)).padStart(2, '0')}`; const day = sunlight(h, sun, hemi, scene, new THREE.Vector3()); sky.set('#0b1019').lerp(new THREE.Color('#a9bccb'), day); scene.fog!.color.copy(sky); };
const wet = () => { const w = +input('wet').value; $('wetOut').textContent = `${w}%`; hero.uniforms.uWet.value = w / 100; };
$('hour').oninput = light; $('wet').oninput = wet;
const toggle = (id: string, f: (on: boolean) => void) => { $(id).onclick = () => { const on = $(id).getAttribute('aria-pressed') !== 'true'; $(id).setAttribute('aria-pressed', String(on)); f(on); }; };
toggle('run', on => { running = on; plume.visible = on; }); toggle('wire', on => { wire.visible = on; }); toggle('turn', on => { orbit.autoRotate = on; });
const resize = () => { r.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; if (innerWidth <= 600) cam.setViewOffset(innerWidth, innerHeight, 0, $('bar').offsetHeight / 2, innerWidth, innerHeight); else cam.clearViewOffset(); cam.updateProjectionMatrix(); };
addEventListener('resize', () => { resize(); look(view); }); resize(); unit(heroes.has('cdu') ? 'cdu' : [...heroes.keys()][0]); light(); let prev = 0;
r.setAnimationLoop(t => {
  const dt = Math.min(0.1, (t - prev) / 1000); prev = t; shared.uTime.value += dt; power += ((running ? 1 : 0) - power) * Math.min(1, dt * 1.5); hero.uniforms.uRun.value = power; hero.uniforms.uSpin.value += dt * 9 * power;
  (flame.material as THREE.ShaderMaterial).uniforms.uPower.value = power; flame.scale.setScalar(0.75 * power + 0.1); flame.rotation.y = Math.atan2(cam.position.x - flame.position.x, cam.position.z - flame.position.z);
  (plume.material as THREE.ShaderMaterial).uniforms.uScale.value = innerHeight * r.getPixelRatio() / cam.position.distanceTo(orbit.target) / 0.57; orbit.update(); r.render(scene, cam); $('load').style.display = 'none';
});
/** Used by tests/browser/viewer.mjs, which can also hand over a model file straight from disk. */
(window as any).viewer = { look, lod, unit, orbit, cam, set: (h: number, w = 0) => { input('hour').value = String(h); input('wet').value = String(w); light(); wet(); }, load: async (type: string, b64: string) => { heroes.set(type, await readHero(Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer)); unit(type); } };
