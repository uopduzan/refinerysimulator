/** Inspect one detailed unit up close. Run: npm run viewer */
import './style.css';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { heroMaterial, heroes, loadHeroes, skyEnvironment } from '../render/hero';
import { plumeMaterial, shared } from '../render/shaders';
import { sunlight } from '../render/light';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, canvas = $<HTMLCanvasElement>('view');
await loadHeroes();
if (!heroes.has('cdu')) { $('load').textContent = 'The model could not be loaded in this browser.'; throw new Error('model missing'); }
const model = heroes.get('cdu')!, r = new THREE.WebGLRenderer({ canvas, antialias: true });
r.setPixelRatio(Math.min(2, devicePixelRatio)); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 0.1, 300), orbit = new OrbitControls(cam, canvas), sun = new THREE.DirectionalLight(), hemi = new THREE.HemisphereLight(0xbfd2e6, 0x6b5438), sky = new THREE.Color(), hero = heroMaterial(model);
scene.environment = skyEnvironment(r); scene.background = sky; scene.fog = new THREE.Fog(sky, 45, 130); orbit.enableDamping = true; orbit.maxPolarAngle = 1.54; orbit.minDistance = 0.8; orbit.maxDistance = 45;
sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.012; Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 60 }); scene.add(sun, hemi);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#8d7456', roughness: 1 })); ground.position.y = -0.004; ground.receiveShadow = true; scene.add(ground);
const body = new THREE.Mesh(model.lods![0], hero.material); body.castShadow = body.receiveShadow = true; scene.add(body);
const wire = new THREE.Mesh(model.lods![0], new THREE.MeshBasicMaterial({ color: '#101418', wireframe: true, transparent: true, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -1 })); wire.visible = false; scene.add(wire);
const plume = new THREE.Points(new THREE.BufferGeometry(), plumeMaterial()), n = 26; { const p: number[] = [], s: number[] = []; for (const o of model.stacks) for (let i = 0; i < n; i++) { p.push(...o); s.push(i / n); } plume.geometry.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)).setAttribute('aSeed', new THREE.Float32BufferAttribute(s, 1)).setAttribute('aPower', new THREE.Float32BufferAttribute(s.map(() => 0.8), 1)); } plume.frustumCulled = false; scene.add(plume);

const VIEWS: [string, [number, number, number], [number, number, number]][] = [['Whole unit', [-7.6, 6.6, 12.6], [-0.4, 2.7, 0]], ['Game view', [0, 24.8, 17.1], [0, 1.6, 0]], ['Furnace', [-4.6, 2.3, 5.6], [-1.0, 1.1, 1.8]], ['Pumps', [2.5, 1.5, 5.2], [0.5, 0.45, 1.9]]];
const look = (i: number) => { const wide = innerWidth / innerHeight < 0.9 && i < 2 ? 2 : 1, v = VIEWS[i]; orbit.target.set(...v[2]); cam.position.set(...v[1]).sub(orbit.target).multiplyScalar(wide).add(orbit.target); orbit.update(); press('views', i); };
const press = (id: string, i: number) => [...$(id).children].forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
const lod = (i: number) => { body.geometry = wire.geometry = model.lods![i]; $('stat').textContent = `${Math.round(model.lods![i].index!.count / 3).toLocaleString('en-US')} triangles, 1 draw call`; press('lods', i); };
VIEWS.forEach(([t], i) => { const b = document.createElement('button'); b.textContent = t; b.onclick = () => look(i); $('views').append(b); }); ['Close', 'Medium', 'Far'].forEach((t, i) => { const b = document.createElement('button'); b.textContent = t; b.onclick = () => lod(i); $('lods').append(b); });
let hour = 10, running = true;
const light = () => { hour = +$<HTMLInputElement>('hour').value; $('hourOut').textContent = `${Math.floor(hour) % 24}:${String(Math.round((hour % 1) * 60)).padStart(2, '0')}`; const day = sunlight(hour, sun, hemi, scene, new THREE.Vector3()); sky.set('#0b1019').lerp(new THREE.Color('#a9bccb'), day); scene.fog!.color.copy(sky); };
const wet = () => { const w = +$<HTMLInputElement>('wet').value; $('wetOut').textContent = `${w}%`; hero.uniforms.uWet.value = w / 100; };
$('hour').oninput = light; $('wet').oninput = wet;
const toggle = (id: string, f: (on: boolean) => void) => { $(id).onclick = () => { const on = $(id).getAttribute('aria-pressed') !== 'true'; $(id).setAttribute('aria-pressed', String(on)); f(on); }; };
toggle('run', on => { running = on; plume.visible = on; }); toggle('wire', on => { wire.visible = on; }); toggle('turn', on => { orbit.autoRotate = on; });
const resize = () => { r.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; if (innerWidth <= 600) cam.setViewOffset(innerWidth, innerHeight, 0, $('bar').offsetHeight / 2, innerWidth, innerHeight); else cam.clearViewOffset(); cam.updateProjectionMatrix(); }; addEventListener('resize', resize);
resize(); look(0); lod(0); light(); wet(); let prev = 0, power = 1;
r.setAnimationLoop(t => { const dt = Math.min(0.1, (t - prev) / 1000); prev = t; shared.uTime.value += dt; power += ((running ? 1 : 0) - power) * Math.min(1, dt * 1.5); hero.uniforms.uRun.value = power; hero.uniforms.uSpin.value += dt * 9 * power; (plume.material as THREE.ShaderMaterial).uniforms.uScale.value = innerHeight * r.getPixelRatio() / cam.position.distanceTo(orbit.target) / 0.57; orbit.update(); r.render(scene, cam); $('load').hidden = true; $('load').style.display = 'none'; });
(window as any).viewer = { look, lod, r, cam, orbit, set: (h: number, w = 0) => { $<HTMLInputElement>('hour').value = String(h); $<HTMLInputElement>('wet').value = String(w); light(); wet(); } };
