/** Inspect the detailed units up close. Run: npm run viewer */
import './style.css';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { HeroMaterial, heroMaterial, heroes, lodFor, readHero, skyEnvironment, tankRoof } from '../render/hero';
import { sunlight } from '../render/light';
import { flameMaterial, plumeMaterial, shared } from '../render/shaders';
import type { Model } from '../render/models';
import { EQUIPMENT } from '../field/equipment';
import { UNITS } from '../sim/units';
import { Fly } from './fly';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, canvas = $<HTMLCanvasElement>('view'), input = (id: string) => $<HTMLInputElement>(id);
interface Entry { type: string; name: string; about: string; dir: string }
const LIST: Entry[] = [...UNITS.map(u => ({ type: u.type, name: u.name, about: u.blurb, dir: 'models' })), ...EQUIPMENT.map(e => ({ type: e.id, name: e.name, about: e.about, dir: 'scenery' }))], ALL = 'everything';
const r = new THREE.WebGLRenderer({ canvas, antialias: true });
r.setPixelRatio(Math.min(2, devicePixelRatio)); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 0.1, 300), orbit = new OrbitControls(cam, canvas), sun = new THREE.DirectionalLight(), hemi = new THREE.HemisphereLight(0xbfd2e6, 0x6b5438), sky = new THREE.Color();
scene.environment = skyEnvironment(r); scene.background = sky; scene.fog = new THREE.Fog(sky, 45, 130); orbit.enableDamping = true; orbit.maxPolarAngle = 1.54; orbit.minDistance = 0.8; orbit.maxDistance = 45;
sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.012; Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 1, far: 60 }); scene.add(sun, hemi);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#8d7456', roughness: 1 })); ground.position.y = -0.004; ground.receiveShadow = true; scene.add(ground);
/** One model standing on the ground, with its smoke, roof, and flame. */
interface Piece { entry: Entry; model: Model; hero: HeroMaterial; group: THREE.Group; body: THREE.Mesh; wire: THREE.Mesh; box: THREE.Box3; flame?: THREE.Mesh }
const wireMat = new THREE.MeshBasicMaterial({ color: '#101418', wireframe: true, transparent: true, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -1 }), roofGeo = tankRoof(), roofMat = new THREE.MeshStandardMaterial({ color: '#e0a63c', roughness: 0.5, metalness: 0.2 }), flameGeo = new THREE.PlaneGeometry(2.4, 3.8).translate(0, 1.9, 0), flameMat = flameMaterial();
const smoke = plumeMaterial(); smoke.vertexShader = smoke.vertexShader.replace('*uScale', '*uScale/gl_Position.w'); const plume = new THREE.Points(new THREE.BufferGeometry(), smoke); plume.frustumCulled = false; scene.add(plume);
const roads = new THREE.Group(), roadMat = new THREE.MeshStandardMaterial({ color: '#3b3a38', roughness: 0.95 }); scene.add(roads);

let pieces: Piece[] = [], shown = '', wanted = '', detail = 0, running = true, power = 1, view = 0, wireOn = false; const together = () => shown === ALL, extent = new THREE.Box3();
const press = (id: string, i: number) => [...$(id).children].forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
/** Cameras are fitted to the unit, so every size of unit fills the picture. */
const VIEWS: [string, number, number, number][] = [['Whole unit', -31, 20, 1], ['Game view', 0, 55.4, 1.05], ['Ground', -38, 7, 0.55], ['Behind', 150, 24, 1]];
const look = (i: number) => {
  if (!pieces.length) return; view = i; const [, turn, tilt, zoom] = VIEWS[i], yard = together(), flare = !yard && pieces[0].model.flare, s = extent.getSize(new THREE.Vector3()).add(new THREE.Vector3(0, flare ? 2.6 : 0, 0)), a = THREE.MathUtils.degToRad(turn), e = THREE.MathUtils.degToRad(yard && !i ? 28 : tilt), wide = yard ? s.x * 0.8 : Math.hypot(s.x, s.z), tall = s.y * Math.cos(e) + wide * Math.sin(e), t = Math.tan(THREE.MathUtils.degToRad(16)), d = Math.max(tall / 2 / t, wide / 2 / t / Math.max(0.45, cam.aspect * 0.72)) * 0.98 * zoom + (i === 2 ? wide * 0.3 : 0);
  orbit.target.set(0, i === 2 ? Math.min(1.1, s.y * 0.35) : s.y * (yard ? 0.2 : 0.46), 0); cam.position.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)).multiplyScalar(d).add(orbit.target); orbit.update(); press('views', i);
};
const setLod = (p: Piece, i: number) => { const g = p.model.lods![i]; if (p.body.geometry !== g) p.body.geometry = p.wire.geometry = g; };
const lod = (i: number) => { detail = i; press('lods', i); if (together()) return; for (const p of pieces) setLod(p, i); $('stat').textContent = pieces.length ? `${Math.round(pieces[0].model.lods![i].index!.count / 3).toLocaleString('en-US')} triangles, 1 draw call` : ''; };
const fetched = new Map<string, Promise<Model>>();
/** Fetch a model once. A failed one can be tried again. */
function get(e: Entry) {
  const have = heroes.get(e.type); if (have) return Promise.resolve(have); let p = fetched.get(e.type);
  if (!p) { p = fetch(import.meta.env.DEV ? `/assets/${e.dir}/${e.type}.glbz` : `models/${e.type}.glb`).then(async q => { if (!q.ok) throw new Error(`${e.type}: ${q.status}`); const m = await readHero(await q.arrayBuffer()); heroes.set(e.type, m); return m; }); fetched.set(e.type, p); p.catch(() => fetched.delete(e.type)); } return p;
}
function piece(entry: Entry, model: Model, x: number, z: number): Piece {
  const hero = heroMaterial(model), g = model.lods![0], group = new THREE.Group(), body = new THREE.Mesh(g, hero.material), wire = new THREE.Mesh(g, wireMat); body.castShadow = body.receiveShadow = true; wire.visible = wireOn; group.position.set(x, 0, z); group.add(body, wire); scene.add(group);
  if (entry.type === 'tank') { const roof = new THREE.Mesh(roofGeo, roofMat); roof.position.y = 1.15; roof.receiveShadow = true; group.add(roof); } let flame: THREE.Mesh | undefined; if (model.flare) { flame = new THREE.Mesh(flameGeo, flameMat); flame.position.set(...model.flare); group.add(flame); }
  return { entry, model, hero, group, body, wire, flame, box: g.boundingBox!.clone().translate(group.position) };
}
/** Rows with roads between them: equipment in front, the tall units behind. */
function arrange(all: [Entry, Model][]) {
  const spots: [Entry, Model, number, number][] = [], W = 44, GAP = 1, ROAD = 2.4, rows: [Entry, Model][][] = []; let z = 0, used = 1e9, dir = '';
  for (const it of [...all].sort((a, b) => Number(a[0].dir === 'models') - Number(b[0].dir === 'models'))) { const w = it[1].lods![0].boundingBox!.getSize(new THREE.Vector3()).x; if (used + w > W || it[0].dir !== dir) { rows.push([]); used = 0; dir = it[0].dir; } rows[rows.length - 1].push(it); used += w + GAP; }
  for (const row of rows) {
    const b = row.map(r => r[1].lods![0].boundingBox!), wide = b.reduce((n, q) => n + q.max.x - q.min.x + GAP, -GAP), deep = Math.max(...b.map(q => q.max.z - q.min.z)); let x = -wide / 2;
    row.forEach(([e, m], i) => { spots.push([e, m, x - b[i].min.x, z - b[i].max.z]); x += b[i].max.x - b[i].min.x + GAP; }); const road = new THREE.Mesh(new THREE.PlaneGeometry(W + 6, ROAD - 0.7).rotateX(-Math.PI / 2), roadMat); road.position.set(0, 0.004, z + ROAD / 2); road.receiveShadow = true; roads.add(road); z -= deep + ROAD;
  }
  const mid = z / 2; for (const s of spots) s[3] -= mid; for (const r of roads.children) r.position.z -= mid; return spots;
}
async function unit(type: string) {
  wanted = type; input('unit').value = type; const list = type === ALL ? LIST : LIST.filter(e => e.type === type), note = $('load'); let done = 0; const tell = () => { if (wanted === type) note.textContent = list.length > 1 ? `Loading ${done} of ${list.length}` : 'Loading the model'; }; note.hidden = false; tell();
  const got = (await Promise.all(list.map(e => get(e).then(m => { done++; tell(); return [e, m] as [Entry, Model]; }, err => { console.warn(err); return null; })))).filter(q => q !== null); if (wanted !== type) return;
  if (!got.length) { note.textContent = 'This model could not be loaded. Choose it again to retry.'; return; } note.hidden = true;
  for (const p of pieces) { scene.remove(p.group); p.hero.material.dispose(); } roads.children.forEach(c => (c as THREE.Mesh).geometry.dispose()); roads.clear(); shown = type; const yard = together();
  pieces = (yard ? arrange(got) : got.map(([e, m]) => [e, m, 0, 0] as [Entry, Model, number, number])).map(a => piece(...a)); extent.makeEmpty(); for (const p of pieces) extent.union(p.box);
  const at: number[] = [], seed: number[] = [], n = 26; for (const p of pieces) for (const o of p.model.stacks) for (let i = 0; i < n; i++) { at.push(o[0] + p.group.position.x, o[1], o[2] + p.group.position.z); seed.push(i / n); }
  plume.geometry.dispose(); plume.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(at, 3)).setAttribute('aSeed', new THREE.Float32BufferAttribute(seed, 1)).setAttribute('aPower', new THREE.Float32BufferAttribute(seed.map(() => 0.8), 1)) as THREE.BufferGeometry;
  const half = yard ? 20 : 8, c = sun.shadow.camera; Object.assign(c, { left: -half, right: half, top: half, bottom: -half, far: yard ? 90 : 60 }); c.updateProjectionMatrix(); orbit.maxDistance = yard ? 110 : 45; [...$('lods').children].forEach(b => { (b as HTMLButtonElement).disabled = yard; });
  $('about').textContent = yard ? 'All 14 units and 31 pieces of equipment, side by side. Use the free camera to fly between them.' : pieces[0].entry.about; $('stat').textContent = 'Detail changes with distance'; lod(detail); wet(); light(); fly.on ? fly.start(home()) : look(view); try { history.replaceState(null, '', '#' + type); } catch { /* not allowed in some frames */ }
}
/** Where the free camera starts: in front of what is shown, at about the height of a low roof. */
const home = () => new THREE.Vector3(extent.min.x * 0.25, Math.max(0.8, extent.max.y * 0.3), extent.max.z + (together() ? 5 : 4));
const button = (id: string, text: string, f: () => void) => { const b = document.createElement('button'); b.textContent = text; b.onclick = f; $(id).append(b); };
VIEWS.forEach(([t], i) => button('views', t, () => look(i))); ['Close', 'Medium', 'Far'].forEach((t, i) => button('lods', t, () => lod(i)));
$('unit').append(new Option('Everything together', ALL)); for (const [label, dir] of [['Refinery units', 'models'], ['Equipment', 'scenery']]) { const g = document.createElement('optgroup'); g.label = label; for (const e of LIST) if (e.dir === dir) g.append(new Option(e.name, e.type)); $('unit').append(g); } $('unit').onchange = () => unit(input('unit').value);
const focus = new THREE.Vector3(), light = () => { const h = +input('hour').value; $('hourOut').textContent = `${Math.floor(h) % 24}:${String(Math.round((h % 1) * 60)).padStart(2, '0')}`; const day = sunlight(h, sun, hemi, scene, focus); sky.set('#0b1019').lerp(new THREE.Color('#a9bccb'), day); scene.fog!.color.copy(sky); };
const wet = () => { const w = +input('wet').value; $('wetOut').textContent = `${w}%`; for (const p of pieces) p.hero.uniforms.uWet.value = w / 100; };
$('hour').oninput = light; $('wet').oninput = wet;
const toggle = (id: string, f: (on: boolean) => void) => { $(id).onclick = () => { const on = $(id).getAttribute('aria-pressed') !== 'true'; $(id).setAttribute('aria-pressed', String(on)); f(on); }; };
toggle('run', on => { running = on; plume.visible = on; }); toggle('wire', on => { wireOn = on; for (const p of pieces) p.wire.visible = on; }); toggle('turn', on => { orbit.autoRotate = on; });
const resize = () => { r.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; if (innerWidth <= 600) cam.setViewOffset(innerWidth, innerHeight, 0, $('bar').offsetHeight / 2, innerWidth, innerHeight); else cam.setViewOffset(innerWidth, innerHeight, -$('bar').offsetWidth / 2, 0, innerWidth, innerHeight); if (fly.on) cam.clearViewOffset(); cam.updateProjectionMatrix(); };
/** The free camera. Entering it hides the panel; leaving it puts the orbit point in front of the camera, so the view does not jump. */
const fly = new Fly(cam, canvas, on => {
  orbit.enabled = !on; $('bar').hidden = on; $('hud').hidden = !on; cam.fov = on ? 60 : 32; resize(); if (on) return; let d = 4; const p = cam.position, v = cam.getWorldDirection(new THREE.Vector3()); if (v.y < -0.05) d = Math.min(20, p.y / -v.y); orbit.target.copy(p).addScaledVector(v, d); orbit.target.y = Math.max(0.1, orbit.target.y); orbit.update(); press('views', -1); $('fly').focus();
}, { stick: $('stick'), up: $('up'), down: $('down') });
$('fly').onclick = () => { if (!pieces.length) return; (document.activeElement as HTMLElement)?.blur(); fly.start(home()); }; $('land').onclick = () => fly.stop();
/** Name what the middle of the screen points at. */
const ray = new THREE.Ray(), hit = new THREE.Vector3(); let seen: Piece | null | undefined;
function name() {
  ray.origin.copy(cam.position); cam.getWorldDirection(ray.direction); let best: Piece | null = null, near = 40; for (const p of pieces) { const d = p.box.containsPoint(cam.position) ? 0 : ray.intersectBox(p.box, hit) ? hit.distanceTo(cam.position) : 1e9; if (d < near) { near = d; best = p; } }
  if (best === seen) return; seen = best; $('seen').hidden = !best; if (best) { $('seenName').textContent = best.entry.name; $('seenAbout').textContent = best.entry.about; }
}
addEventListener('resize', () => { resize(); if (!fly.on) look(view); }); resize(); light(); const first = location.hash.slice(1); unit(first === ALL || LIST.some(e => e.type === first) ? first : 'cdu'); addEventListener('hashchange', () => { const h = location.hash.slice(1); if (h !== wanted && (h === ALL || LIST.some(e => e.type === h))) unit(h); }); let prev = 0;
r.setAnimationLoop(t => {
  const dt = Math.min(0.1, (t - prev) / 1000); prev = t; shared.uTime.value += dt; power += ((running ? 1 : 0) - power) * Math.min(1, dt * 1.5); if (fly.on) { fly.step(dt); name(); } else orbit.update();
  if (together()) { // shadows follow the camera, and distant models get simpler
    const v = cam.getWorldDirection(hit), reach = v.y < -0.1 ? Math.min(16, cam.position.y / -v.y) : 12, x = Math.round((cam.position.x + v.x * reach) / 2) * 2, z = Math.round((cam.position.z + v.z * reach) / 2) * 2; if (x !== focus.x || z !== focus.z) { focus.set(x, 0, z); light(); }
    const px = innerHeight / 2 / Math.tan((cam.fov * Math.PI) / 360); for (const p of pieces) setLod(p, lodFor(px / Math.max(0.5, p.box.distanceToPoint(cam.position) + 1)));
  } else if (focus.x || focus.z) { focus.set(0, 0, 0); light(); }
  flameMat.uniforms.uPower.value = power; for (const p of pieces) { p.hero.uniforms.uRun.value = power; p.hero.uniforms.uSpin.value += dt * 9 * power; if (p.flame) { p.flame.scale.setScalar(0.75 * power + 0.1); p.flame.getWorldPosition(hit); p.flame.rotation.y = Math.atan2(cam.position.x - hit.x, cam.position.z - hit.z); } }
  smoke.uniforms.uScale.value = innerHeight * r.getPixelRatio() / 2 / Math.tan((cam.fov * Math.PI) / 360); r.render(scene, cam);
});
/** Used by tests/browser/viewer.mjs, which can also hand over a model file straight from disk. */
(window as any).viewer = { look, lod, unit, orbit, cam, fly, get shown() { return shown; }, set: (h: number, w = 0) => { input('hour').value = String(h); input('wet').value = String(w); light(); wet(); }, load: async (type: string, b64: string) => { heroes.set(type, await readHero(Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer)); await unit(type); } };
