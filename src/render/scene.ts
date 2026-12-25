import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { describe, vol } from '../sim/material';
import { Cell } from '../sim/route';
import { UNITS, unit } from '../sim/units';
import { HT, Link, Machine, Port, W, World } from '../sim/world';
import { Construction, printable } from './construct';
import { DisasterFx } from './disaster';
import { HeroMaterial, heroMaterial, lodFor, skyEnvironment, tankRoof } from './hero';
import { sunlight } from './light';
import { Model, model } from './models';
import type { Quality } from './quality';
import { coreMaterial, flameMaterial, glowMaterial, groundMaterial, pipeMaterial, plumeMaterial, shared } from './shaders';

const LOW = 0.32, HIGH = 0.68, PR = 0.13;
/** Soft round glow for lamps. */
function dotTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, '#fff'); r.addColorStop(0.12, '#ffffffd0'); r.addColorStop(0.35, '#ffffff38'); r.addColorStop(1, '#fff0'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c);
}
interface MView { group: THREE.Group; body: THREE.Mesh; cores: THREE.Mesh[]; roof?: THREE.Mesh; flame?: THREE.Mesh; glow?: THREE.Mesh; model: Model; hero?: HeroMaterial; pick: THREE.Mesh; site?: Construction }
interface LView { mesh: THREE.Mesh; mat: THREE.ShaderMaterial; phase: number }

export class Scene {
  renderer: THREE.WebGLRenderer; scene = new THREE.Scene(); cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 400);
  focus = new THREE.Vector3(30, 0, 26); zoom = 34; xray = false;
  private sun = new THREE.DirectionalLight(0xfff0d8, 2.6); private hemi = new THREE.HemisphereLight(0xbfd2e6, 0x6b5438, 0.9);
  private ground = groundMaterial(); private solid = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0.28 }); private ghostly = new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: 0.16, depthWrite: false });
  private mviews = new Map<number, MView>(); private lviews = new Map<number, LView>(); private ports = new THREE.Group(); private version = -1; private world?: World;
  private plume: THREE.Points; private lamps: THREE.Points; private plumeOwner: { m: Machine; from: number; n: number }[] = [];
  private ghost = new THREE.Group(); private preview = new THREE.Group(); private ring: THREE.Mesh; private clock = 0;
  /** Fires and explosions. Pipes sit much lower here than on site, so a pipe fire starts lower too. */
  fx = new DisasterFx({ scale: 1 / 8, surface: heroMaterial, pipe: (id, cell) => { const c = this.world?.links.find(l => l.id === id)?.path; if (!c) return null; const p = c[Math.min(cell, c.length - 1)]; return new THREE.Vector3((p.x + 0.5) * 8, 3.5, (p.y + 0.5) * 8); },
    drones: (m, line) => { const v = this.mviews.get(m.id)!, d = unit(m.type), c = new Construction(v.model.geo, d.w, d.h, 1, line); this.place(c.group, m.type, m.x, m.y, m.rot); return c; } });
  portState: { from?: Port; hover?: string; hint?: Set<string> } = {};
  private portGeo: THREE.BufferGeometry; private mats = { out: new THREE.MeshBasicMaterial({ color: '#ff8c1a' }), in: new THREE.MeshBasicMaterial({ color: '#37a9ff' }), good: new THREE.MeshBasicMaterial({ color: '#8dff6a' }), dim: new THREE.MeshBasicMaterial({ color: '#4c4a45', transparent: true, opacity: 0.45 }) };

  constructor(canvas: HTMLCanvasElement) {
    const r = (this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: false }));
    r.setPixelRatio(Math.min(2, devicePixelRatio)); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping;
    this.scene.background = new THREE.Color('#2a2117'); this.scene.environment = skyEnvironment(r);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096); this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.02; this.scene.add(this.sun, this.sun.target, this.hemi, this.ports, this.ghost, this.preview);
    const g = new THREE.Mesh(new THREE.PlaneGeometry(W + 120, HT + 120), this.ground.material); g.rotation.x = -Math.PI / 2; g.position.set(W / 2, 0, HT / 2); g.receiveShadow = true; this.scene.add(g);
    const s = new THREE.Shape(); s.moveTo(0.42, 0); s.lineTo(0.02, 0.34); s.lineTo(0.02, 0.15); s.lineTo(-0.4, 0.15); s.lineTo(-0.4, -0.15); s.lineTo(0.02, -0.15); s.lineTo(0.02, -0.34); s.closePath(); this.portGeo = new THREE.ShapeGeometry(s).rotateX(-Math.PI / 2);
    this.plume = new THREE.Points(new THREE.BufferGeometry(), plumeMaterial()); this.lamps = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ map: dotTexture(), color: '#ffc56b', size: 7, sizeAttenuation: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); this.plume.frustumCulled = this.lamps.frustumCulled = false; this.plume.renderOrder = 5; this.scene.add(this.plume, this.lamps);
    this.ring = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: '#ffd23f', transparent: true, opacity: 0.9 })); this.scene.add(this.ring, this.fx.root); this.resize();
  }
  /** Picture quality for the blueprint. */
  quality(q: Quality) {
    this.renderer.setPixelRatio(Math.min(q.pixels, q.pixels < 1 ? 1 : devicePixelRatio)); this.sun.castShadow = q.shadow > 0; if (q.shadow) { this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; this.sun.shadow.mapSize.setScalar(Math.min(q.shadow, 2048)); } this.plume.visible = q.steam; this.fx.quality(q); this.resize();
  }
  resize() { const w = innerWidth, h = innerHeight; this.renderer.setSize(w, h, false); this.view(); }
  private view() {
    const a = innerWidth / innerHeight, hh = this.zoom / 2; this.cam.left = -hh * a; this.cam.right = hh * a; this.cam.top = hh; this.cam.bottom = -hh; this.cam.updateProjectionMatrix();
    this.cam.position.set(this.focus.x, 90, this.focus.z + 62); this.cam.lookAt(this.focus); this.cam.updateMatrixWorld();
  }
  pan(dx: number, dy: number) { this.focus.x = THREE.MathUtils.clamp(this.focus.x + dx, 0, W); this.focus.z = THREE.MathUtils.clamp(this.focus.z + dy, 0, HT); this.view(); }
  setZoom(z: number) { this.zoom = THREE.MathUtils.clamp(z, 5, 72); this.view(); }
  /** Point on the ground under a screen position, in tiles. */
  pick(px: number, py: number) { const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2((px / innerWidth) * 2 - 1, -(py / innerHeight) * 2 + 1), this.cam); const t = -r.ray.origin.y / r.ray.direction.y; return { x: r.ray.origin.x + r.ray.direction.x * t, y: r.ray.origin.z + r.ray.direction.z * t }; }
  project(x: number, h: number, z: number) { const v = new THREE.Vector3(x, h, z).project(this.cam); return { x: (v.x + 1) / 2 * innerWidth, y: (1 - v.y) / 2 * innerHeight }; }
  height(type: string) { return model(type).top; }
  /** Find a unit by its drawn shape, so clicking a tall column works. */
  pickMachine(px: number, py: number): Machine | undefined {
    const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2((px / innerWidth) * 2 - 1, -(py / innerHeight) * 2 + 1), this.cam);
    const hit = r.intersectObjects([...this.mviews.values()].map(v => v.pick), false)[0]; if (!hit || !this.world) return;
    for (const [id, v] of this.mviews) if (v.pick === hit.object) return this.world.machines.find(m => m.id === id);
  }

  private place(o: THREE.Object3D, type: string, x: number, y: number, rot: number) { const d = unit(type), s = rot % 2 ? [d.h, d.w] : [d.w, d.h]; o.position.set(x + s[0] / 2, 0, y + s[1] / 2); o.rotation.y = -rot * Math.PI / 2; }
  private machineView(m: Machine): MView {
    const mo = model(m.type), group = new THREE.Group(), hero = mo.lods && heroMaterial(mo), body = new THREE.Mesh(mo.geo, hero?.material ?? this.solid), pick = mo.lods ? new THREE.Mesh(mo.lods[2]) : body; body.castShadow = body.receiveShadow = true; group.add(body); if (pick !== body) { pick.visible = false; group.add(pick); } this.place(group, m.type, m.x, m.y, m.rot); group.updateMatrixWorld(true);
    const cores = mo.cores.map(c => { const me = new THREE.Mesh(new THREE.CylinderGeometry(c.r, c.r, c.h, 22), coreMaterial(c.hot, c.cool)); me.position.set(c.x, c.y, c.z); if (c.lying) me.rotation.z = Math.PI / 2; me.visible = false; group.add(me); return me; });
    const v: MView = { group, body, cores, model: mo, hero, pick };
    if (m.type === 'tank') { v.roof = new THREE.Mesh(tankRoof(), new THREE.MeshStandardMaterial({ roughness: 0.5, metalness: 0.2 })); v.roof.receiveShadow = true; group.add(v.roof); }
    if (mo.flare) { v.flame = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 3.8).translate(0, 1.9, 0), flameMaterial()); v.flame.position.set(...mo.flare); v.flame.rotation.y = -group.rotation.y; v.flame.renderOrder = 8; v.glow = new THREE.Mesh(new THREE.PlaneGeometry(13, 13), glowMaterial('#ff7a26')); v.glow.position.set(mo.flare[0], mo.flare[1] + 1, mo.flare[2]); v.glow.renderOrder = 7; group.add(v.flame, v.glow); }
    if (m.built < 1) { const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: 0.28 }), d = unit(m.type); v.site = new Construction(mo.geo, d.w, d.h, 1, printable(mat, 1)); body.material = mat; group.add(v.site.group); }
    this.scene.add(group); return v;
  }
  private pipeGeo(path: Cell[], start: number, end: number, lift: number) {
    // East-west pipes run low and north-south pipes run high, so crossings always read clearly.
    const D = [[1, 0], [0, 1], [-1, 0], [0, -1]], pts: THREE.Vector3[] = [], c = path.map(p => [p.x + 0.5, p.y + 0.5] as const);
    const lev = (dx: number) => (dx !== 0 ? LOW : HIGH) + lift, push = (x: number, y: number, z: number) => { const l = pts.at(-1); if (!l || l.distanceTo(new THREE.Vector3(x, y, z)) > 1e-3) pts.push(new THREE.Vector3(x, y, z)); };
    push(c[0][0] - D[start][0] * 0.62, lev(D[start][0]), c[0][1] - D[start][1] * 0.62);
    let dx = D[start][0];
    c.forEach((p, i) => { const nd = i < c.length - 1 ? Math.sign(c[i + 1][0] - p[0]) : D[end][0]; if ((nd !== 0) !== (dx !== 0)) { push(p[0], lev(dx), p[1]); push(p[0], lev(nd), p[1]); } dx = nd; });
    const last = c.at(-1)!; push(last[0] + D[end][0] * 0.62, lev(D[end][0]), last[1] + D[end][1] * 0.62);
    const gs: THREE.BufferGeometry[] = []; let dist = 0;
    const tag = (g: THREE.BufferGeometry, f: (y: number) => number) => { const n = g.attributes.position.count, a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = f(g.attributes.position.getY(i)); g.setAttribute('aDist', new THREE.BufferAttribute(a, 1)); g.deleteAttribute('uv'); return g; };
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i], len = a.distanceTo(b), d = b.clone().sub(a).normalize(), g = tag(new THREE.CylinderGeometry(PR, PR, len, 10), y => dist + y + len / 2);
      g.applyMatrix4(new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d), new THREE.Vector3(1, 1, 1))); gs.push(g); dist += len;
      if (i < pts.length - 1) { const at = dist, s = tag(new THREE.SphereGeometry(PR * 1.12, 10, 8), () => at); s.translate(b.x, b.y, b.z); gs.push(s); }
      if (len > 2.5) for (let k = 1.5; k < len - 0.5; k += 3) { const p = a.clone().addScaledVector(d, k), f = tag(new THREE.CylinderGeometry(PR * 1.5, PR * 1.5, 0.07, 10), () => dist - len + k); f.applyMatrix4(new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d), new THREE.Vector3(1, 1, 1))); gs.push(f); }
    }
    return mergeGeometries(gs)!;
  }
  private rebuild(w: World) {
    if (this.world !== w) { for (const v of this.mviews.values()) this.scene.remove(v.group); for (const v of this.lviews.values()) this.scene.remove(v.mesh); this.mviews.clear(); this.lviews.clear(); this.world = w; }
    const ids = new Set(w.machines.map(m => m.id)), lids = new Set(w.links.map(l => l.id));
    for (const [id, v] of this.mviews) if (!ids.has(id)) { this.scene.remove(v.group); v.hero?.material.dispose(); this.mviews.delete(id); }
    for (const [id, v] of this.lviews) if (!lids.has(id)) { this.scene.remove(v.mesh); v.mesh.geometry.dispose(); v.mat.dispose(); this.lviews.delete(id); }
    for (const m of w.machines) if (!this.mviews.has(m.id)) this.mviews.set(m.id, this.machineView(m));
    for (const l of w.links) if (!this.lviews.has(l.id)) { const a = w.portsAt(w.byId(l.a)).find(p => p.out && p.index === l.ap)!, b = w.portsAt(w.byId(l.b)).find(p => !p.out && p.index === l.bp)!, mat = pipeMaterial(), mesh = new THREE.Mesh(this.pipeGeo(l.path, a.dir, (b.dir + 2) % 4, (l.id % 7) * 0.004), mat); mesh.castShadow = true; mesh.userData.link = l.id; this.scene.add(mesh); this.lviews.set(l.id, { mesh, mat, phase: 0 }); }
    this.ports.clear(); const used = new Set(w.links.flatMap(l => [`${l.a}o${l.ap}`, `${l.b}i${l.bp}`]));
    for (const p of w.ports()) { const me = new THREE.Mesh(this.portGeo, p.out ? this.mats.out : this.mats.in); me.position.set(p.x + 0.5, 0.05, p.y + 0.5); me.rotation.y = -(p.out ? p.dir : (p.dir + 2) % 4) * Math.PI / 2; me.userData = { port: p, used: used.has(p.key) }; this.ports.add(me); }
    const pp: number[] = [], ps: number[] = [], lp: number[] = []; this.plumeOwner = [];
    for (const m of w.machines) { const v = this.mviews.get(m.id)!, t = new THREE.Vector3(), from = ps.length; for (const s of v.model.stacks) for (let i = 0; i < 16; i++) { t.set(...s).applyMatrix4(v.group.matrixWorld); pp.push(t.x, t.y, t.z); ps.push(i / 16 + Math.random() * 0.05); } if (ps.length > from) this.plumeOwner.push({ m, from, n: ps.length - from }); for (const s of v.model.lamps) { t.set(...s).applyMatrix4(v.group.matrixWorld); lp.push(t.x, t.y, t.z); } }
    const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); pg.setAttribute('aSeed', new THREE.Float32BufferAttribute(ps, 1)); pg.setAttribute('aPower', new THREE.Float32BufferAttribute(ps.map(() => 0), 1)); this.plume.geometry.dispose(); this.plume.geometry = pg;
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3)); this.lamps.geometry.dispose(); this.lamps.geometry = lg; this.version = w.version;
  }

  showGhost(type: string | null, x = 0, y = 0, rot = 0, ok = true, w?: World) {
    (this.ghost.children[0] as THREE.Mesh | undefined)?.geometry.dispose(); this.ghost.clear(); this.ground.grid.value = type ? 1 : this.portState.from ? 0.7 : 0.0; if (!type || !w) return;
    const d = unit(type), s = rot % 2 ? [d.h, d.w] : [d.w, d.h], pad = new THREE.Mesh(new THREE.PlaneGeometry(s[0], s[1]).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: ok ? '#6fe05a' : '#ff4a33', transparent: true, opacity: 0.4, depthWrite: false })); pad.position.set(x + s[0] / 2, 0.04, y + s[1] / 2);
    const body = new THREE.Mesh(model(type).geo, new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: 0.62 })); this.place(body, type, x, y, rot); this.ghost.add(pad, body);
    for (const p of w.portsAt({ id: -1, type, x, y, rot } as Machine)) { const me = new THREE.Mesh(this.portGeo, p.out ? this.mats.out : this.mats.in); me.position.set(p.x + 0.5, 0.07, p.y + 0.5); me.rotation.y = -(p.out ? p.dir : (p.dir + 2) % 4) * Math.PI / 2; this.ghost.add(me); }
  }
  showPath(path: Cell[] | null) { (this.preview.children[0] as THREE.Mesh | undefined)?.geometry.dispose(); this.preview.clear(); if (!path) return; const g = new THREE.PlaneGeometry(0.62, 0.62).rotateX(-Math.PI / 2), m = new THREE.MeshBasicMaterial({ color: '#8dff6a', transparent: true, opacity: 0.6, depthWrite: false }); for (const c of path) { const t = new THREE.Mesh(g, m); t.position.set(c.x + 0.5, 0.06, c.y + 0.5); this.preview.add(t); } }
  private select(w: World, sel: Machine | Link | null) {
    for (const [id, v] of this.lviews) v.mat.uniforms.uLit.value = sel && 'path' in sel && sel.id === id ? 1 : 0;
    if (!sel || 'path' in sel) { this.ring.visible = false; return; }
    const s = w.size(unit(sel.type), sel.rot), key = `${s.w}x${s.h}`; this.ring.visible = true; this.ring.position.set(sel.x + s.w / 2, 0.05, sel.y + s.h / 2);
    if (this.ring.userData.key !== key) { this.ring.userData.key = key; const gs: THREE.BufferGeometry[] = [], a = s.w / 2 + 0.12, b = s.h / 2 + 0.12, L = 0.75, t = 0.11; for (const sx of [-1, 1]) for (const sz of [-1, 1]) { gs.push(new THREE.BoxGeometry(L, 0.05, t).translate(sx * (a - L / 2), 0, sz * b), new THREE.BoxGeometry(t, 0.05, L).translate(sx * a, 0, sz * (b - L / 2))); } this.ring.geometry.dispose(); this.ring.geometry = mergeGeometries(gs)!; }
  }
  frame(w: World, dt: number, speed: number, sel: Machine | Link | null) {
    if (w.version !== this.version || w !== this.world) this.rebuild(w);
    this.clock += dt; shared.uTime.value = this.clock;
    const day = sunlight(w.hour, this.sun, this.hemi, this.scene, this.focus), lod = lodFor((innerHeight * this.renderer.getPixelRatio()) / this.zoom);
    const sc = this.sun.shadow.camera, ext = Math.max(this.zoom * 0.95, 9); if (sc.right !== ext) { sc.left = sc.bottom = -ext; sc.right = sc.top = ext; sc.far = 140; sc.updateProjectionMatrix(); }
    (this.lamps.material as THREE.PointsMaterial).opacity = 0.95 * (1 - day); (this.lamps.material as THREE.PointsMaterial).size = THREE.MathUtils.clamp(1100 / this.zoom, 6, 60);
    this.ground.material.color.setScalar(1);
    for (const m of w.machines) {
      const v = this.mviews.get(m.id)!; if (v.site) { v.site.update(m.built, this.clock, speed > 0); if (v.flame) v.flame.visible = v.glow!.visible = false; if (v.roof) v.roof.visible = false; if (m.built < 1) continue; v.site.dispose(); v.group.remove(v.site.group); v.site = undefined; if (v.flame) v.flame.visible = v.glow!.visible = true; if (v.roof) v.roof.visible = true; }
      v.body.material = this.xray ? this.ghostly : v.hero?.material ?? this.solid;
      if (v.hero) { const run = speed ? Math.min(1, m.util * 1.3) : 0, u = v.hero.uniforms; v.body.geometry = v.model.lods![lod]; u.uRun.value += (run - u.uRun.value) * Math.min(1, dt * 1.5); u.uSpin.value += dt * 9 * u.uRun.value; this.fx.paint(w, m, u); }
      v.body.castShadow = !this.xray;
      for (const c of v.cores) { c.visible = this.xray; (c.material as THREE.ShaderMaterial).uniforms.uRun.value = speed ? Math.min(1, m.util * 1.3) : 0; }
      if (v.roof) { v.roof.visible = m.damage < 0.35 || m.mend > 0.6; const f = vol(m.ins[0].m) / 150; v.roof.position.y = 0.2 + f * 1.5; (v.roof.material as THREE.MeshStandardMaterial).color.set(f > 0.001 ? describe(m.ins[0].m).color : '#77746c'); }
      if (v.flame) { const p = Math.min(1, m.inFlow[0] / 2.5), on = Math.max(m.inFlow[0] > 0.02 ? 0.35 + 0.65 * p : 0.12, w.surge * 1.9), flick = 0.92 + 0.08 * Math.sin(this.clock * 13); (v.flame.material as THREE.ShaderMaterial).uniforms.uPower.value = Math.min(1, on * 2); v.flame.scale.setScalar(on * 1.15 + 0.1); (v.glow!.material as THREE.ShaderMaterial).uniforms.uPower.value = on * flick * (0.22 + 0.5 * (1 - day)); v.glow!.quaternion.copy(v.group.quaternion).invert().multiply(this.cam.quaternion); }
    }
    const pw = this.plume.geometry.getAttribute('aPower') as THREE.BufferAttribute | undefined; if (pw) { for (const o of this.plumeOwner) for (let i = 0; i < o.n; i++) pw.setX(o.from + i, Math.min(1, o.m.util * 1.4)); pw.needsUpdate = true; } (this.plume.material as THREE.ShaderMaterial).uniforms.uScale.value = (innerHeight / this.zoom) * this.renderer.getPixelRatio();
    for (const l of w.links) { const v = this.lviews.get(l.id)!, on = l.flow > 0.02; v.phase += dt * Math.min(3, speed) * (on ? 0.25 + Math.min(1, l.flow / 25) * 1.1 : 0); v.mat.uniforms.uPhase.value = v.phase; v.mat.uniforms.uFlow.value = on ? l.flow : 0; v.mat.uniforms.uColor.value.set(vol(l.sample) > 1e-6 ? describe(l.sample).color : '#77736a'); }
    const from = this.portState.from, pulse = 1 + 0.16 * Math.sin(this.clock * 6);
    for (const o of this.ports.children as THREE.Mesh[]) { const p = o.userData.port as Port, hot = p.key === this.portState.hover; let mat: THREE.Material = p.out ? this.mats.out : this.mats.in, s = 1, vis = !o.userData.used || hot || !!from; if (from) { const can = p.out !== from.out && p.machine.id !== from.machine.id; mat = p.key === from.key || (hot && can) ? this.mats.good : can ? mat : this.mats.dim; s = can ? pulse : 0.8; } if (!from && this.portState.hint?.has(p.key)) { mat = this.mats.good; s = 1.25 * pulse; } if (hot) s = 1.35; o.material = mat; o.scale.setScalar(s); o.visible = vis; }
    this.select(w, sel);
    for (const i of w.incidents) { const v = this.lviews.get(i.link); if (v) v.mat.uniforms.uLit.value = Math.max(v.mat.uniforms.uLit.value, 0.5 + 0.5 * Math.sin(this.clock * 7)); }
    this.fx.update(w, speed ? dt : 0, this.cam, day); const home = this.cam.position.clone(), turn = this.cam.quaternion.clone(); this.fx.rattle(this.cam, this.zoom * 2); this.renderer.render(this.scene, this.cam); this.cam.position.copy(home); this.cam.quaternion.copy(turn); this.cam.updateMatrixWorld();
  }
  /** Render each unit once for the build bar. */
  icons(px = 112): Record<string, string> {
    const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); r.setSize(px, px); r.toneMapping = THREE.ACESFilmicToneMapping;
    const s = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 100), sun = new THREE.DirectionalLight(0xfff0d8, 3); sun.position.set(-4, 8, 5); s.add(sun, new THREE.HemisphereLight(0xcfdcec, 0x7a6244, 1.7)); const out: Record<string, string> = {};
    for (const u of UNITS) { const mo = model(u.type), me = new THREE.Mesh(mo.geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.65, metalness: 0.1 })); s.add(me); const box = new THREE.Box3().setFromBufferAttribute(mo.geo.attributes.position as THREE.BufferAttribute), c = box.getCenter(new THREE.Vector3()), R = box.getSize(new THREE.Vector3()).length() * 0.44; cam.left = cam.bottom = -R; cam.right = cam.top = R; cam.position.set(c.x + 8, c.y + 13, c.z + 18); cam.lookAt(c); cam.updateProjectionMatrix(); r.render(s, cam); out[u.type] = r.domElement.toDataURL(); s.remove(me); }
    r.dispose(); r.forceContextLoss(); return out;
  }
}
