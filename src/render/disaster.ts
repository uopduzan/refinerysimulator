/**
 * Draws every fire, explosion, gas cloud, and water jet. The blueprint and the site each own one, so both show the same event.
 * Everything here works in metres; the blueprint shrinks the result to tiles.
 */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { Blast, Disaster, burning } from '../sim/disaster';
import { vol } from '../sim/material';
import { unit } from '../sim/units';
import { HT, Machine, W, World } from '../sim/world';
import { Construction } from './construct';
import { rigs } from '../field/rig';
import { sceneryMaterial, tint } from '../field/scenery';
import { HeroMaterial, bytes, readHero } from './hero';
import { Model, model } from './models';
import { DROP, DUST, EMBER, FIREBALL, FLAME, GAS, HEAT, Puffs, SCREEN, SMOKE, STEAM } from './puffs';
import type { Quality } from './quality';
import { NOISE, glowMaterial, shared } from './shaders';

const T = 8, UP = new THREE.Vector3(0, 1, 0), rnd = (a: number, b: number) => a + Math.random() * (b - a);
const PROPS = import.meta.glob<string>(['../../assets/scenery/monitor.glbz'], { query: '?url', import: 'default', eager: true });
const props = new Map<string, Model>(); let loading: Promise<void> | undefined;
const loadProps = () => (loading ??= Promise.all(Object.entries(PROPS).map(async ([p, url]) => { try { props.set(p.slice(p.lastIndexOf('/') + 1, -5), await readHero(await bytes(url))); } catch (e) { console.warn('Firefighting model could not be loaded', e); } })).then(() => {}));
/** Same numbers every time for the same seed, so wreckage stays where it fell. */
function dice(seed: number) { let s = (seed * 2654435761) | 0; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export interface FxOptions {
  /** Length of a metre in this view. */
  scale: number;
  /** Where a pipe runs, in metres. */
  pipe: (link: number, cell: number) => THREE.Vector3 | null;
  surface: (m: Model) => HeroMaterial;
  /** Is there open ground for something `r` metres wide? */
  open?: (x: number, z: number, r: number) => boolean;
  /** Is this point inside something solid? Used to give the water a clear path. */
  solid?: (x: number, y: number, z: number) => boolean;
  /** The nozzle of an engine that drove to this fire: null while it is on its way, nothing when none was sent. */
  engine?: (d: Disaster) => THREE.Vector3 | null | undefined;
  /** Repair drones for a unit, sized for this view. `line` receives the height they have reached. */
  drones: (m: Machine, line: { value: number }) => Construction;
}
interface Piece { from: THREE.Vector3; v: THREE.Vector3; land: number; spin: THREE.Vector3; size: number }
interface Site { at: THREE.Vector3; hw: number; hd: number; top: number; r: number; points: THREE.Vector3[]; seats: THREE.Vector3[]; decal: THREE.Mesh; owe: Record<string, number>; pieces: Piece[]; blast: number; mend?: { rig: Construction; line: { value: number } } }
/** Where someone stands to fight a fire. */
export interface Post { at: THREE.Vector3; yaw: number; nozzle: THREE.Vector3 }

function groundMaterial() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: { ...shared, uBurn: { value: 0 }, uPool: { value: 0 }, uSeed: { value: 0 } },
    vertexShader: 'varying vec2 vU; void main(){ vU=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: /* glsl */`uniform float uTime,uDay,uBurn,uPool,uSeed; varying vec2 vU; ${NOISE} ${HEAT}
      void main(){ float r=length(vU), a=atan(vU.y,vU.x); vec2 q=vU*5.+uSeed; float n=fbm(q), ray=fbm(vec2(a*3.2+uSeed,r*1.5)); float soot=smoothstep(1.,.25,r+(ray-.5)*.75+(n-.5)*.35)*uBurn; float grit=.75+.5*noise(vU*70.);
        float edge=.80*uPool+(n-.5)*.28; float oil=smoothstep(edge+.03,edge-.05,r)*step(.01,uPool); float fl=fbm(q*1.8+vec2(uTime*.35,-uTime*1.1)); float hot=oil*smoothstep(.34,.72,fl+.16*(1.-r))*min(1.,uPool*2.);
        vec3 c=mix(vec3(.022,.019,.017)*grit*mix(.2,1.,uDay),vec3(.012,.010,.009),oil); c=mix(c,heat(.25+fl*.75),hot); float al=clamp(max(soot*.9,oil*.95),0.,1.); if(al<.004) discard; gl_FragColor=vec4(c,1.);
        ${SCREEN}
        gl_FragColor=vec4(gl_FragColor.rgb*al,al); }` });
}
/** The pressure wave: a thin bright shell that races outward and dims. */
const shellMaterial = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uFade: { value: 0 } },
  vertexShader: 'varying vec3 vN,vV; void main(){ vec4 w=modelMatrix*vec4(position,1.); vN=normalize(mat3(modelMatrix)*normal); vV=isOrthographic?vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]):normalize(cameraPosition-w.xyz); gl_Position=projectionMatrix*viewMatrix*w; }',
  fragmentShader: 'uniform float uFade; varying vec3 vN,vV; void main(){ float rim=pow(1.-abs(dot(normalize(vN),normalize(vV))),5.); gl_FragColor=vec4(vec3(1.,.93,.82)*rim*uFade,1.); }' });
const waterMaterial = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...shared, uFrom: { value: 0 } },
  vertexShader: 'varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform float uTime,uDay; varying vec2 vU; ${NOISE} void main(){ float x=abs(vU.x*2.-1.), y=vU.y; float n=noise(vec2(vU.x*5.,y*70.-uTime*26.))*.6+noise(vec2(vU.x*11.,y*160.-uTime*44.))*.4; float tear=mix(.15,1.15,y); float a=smoothstep(1.,.35,x+n*tear*.55)*smoothstep(tear*.62-.35,tear*.62+.1,n)*mix(.95,.5,y); vec3 c=mix(vec3(.55,.68,.78),vec3(.95,.98,1.),smoothstep(.45,.9,n))*mix(.28,1.,uDay); gl_FragColor=vec4(c,a); }` });
/** Torn plate, pipe stub, and bent beam. */
function wreckage() {
  const bend = (g: THREE.BufferGeometry, k: number) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + k * p.getX(i) ** 2 + 0.12 * Math.sin(p.getZ(i) * 5 + p.getX(i) * 3)); g.computeVertexNormals(); return g; };
  return [bend(new THREE.BoxGeometry(1.6, 0.04, 1.1, 8, 1, 6), 0.3), mergeGeometries([new THREE.CylinderGeometry(0.16, 0.16, 1.7, 14, 4, true).rotateZ(1.571), new THREE.CylinderGeometry(0.29, 0.29, 0.09, 14).rotateZ(1.571).translate(0.85, 0, 0)])!, bend(mergeGeometries([new THREE.BoxGeometry(2.4, 0.03, 0.24, 8, 1, 1).translate(0, 0.13, 0), new THREE.BoxGeometry(2.4, 0.03, 0.24, 8, 1, 1).translate(0, -0.13, 0), new THREE.BoxGeometry(2.4, 0.24, 0.03, 8, 1, 1)])!, 0.1)];
}
class Jet {
  mesh = new THREE.Mesh(new THREE.BufferGeometry(), waterMaterial()); static N = 40; end = new THREE.Vector3(); /** Seconds in the air. */ time = 1; hit = false; on = false;
  constructor() { const n = Jet.N, g = this.mesh.geometry, uv: number[] = [], ix: number[] = []; for (let i = 0; i < n; i++) { uv.push(0, i / (n - 1), 1, i / (n - 1)); if (i) { const k = i * 2; ix.push(k - 2, k - 1, k, k - 1, k + 1, k); } } g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 6), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); this.mesh.frustumCulled = false; this.mesh.renderOrder = 10; this.mesh.visible = false; }
  /** Fly from a nozzle until it lands or `stop` says it struck something. */
  aim(from: THREE.Vector3, v: THREE.Vector3, eye: THREE.Vector3 | null, facing: THREE.Vector3, stop: (p: THREE.Vector3) => boolean) {
    const p = from.clone(), q = v.clone(), path = [p.clone()]; this.hit = false; for (let i = 0; i < 260; i++) { q.y -= 9.8 * 0.03; p.addScaledVector(q, 0.03); path.push(p.clone()); if (stop(p)) { this.hit = true; break; } if (p.y < 0) break; } this.end.copy(p); this.time = path.length * 0.03;
    const a = this.mesh.geometry.attributes.position.array as Float32Array, n = Jet.N, side = new THREE.Vector3(), look = new THREE.Vector3(); for (let i = 0; i < n; i++) { const f = (i / (n - 1)) * (path.length - 1), k = Math.min(path.length - 2, Math.floor(f)), c = path[k].clone().lerp(path[k + 1], f - k); look.copy(eye ? eye.clone().sub(c) : facing); side.copy(path[k + 1]).sub(path[k]).cross(look).normalize().multiplyScalar(0.11 + 1.05 * (i / (n - 1)) ** 1.2); c.clone().sub(side).toArray(a, i * 6); c.add(side).toArray(a, i * 6 + 3); }
    this.mesh.geometry.attributes.position.needsUpdate = true; this.mesh.visible = this.on = true;
  }
}

export class DisasterFx {
  /** Things in metres, and things already in the view's own unit. */
  group = new THREE.Group(); root = new THREE.Group();
  /** Camera shake in metres. */
  shake = 0;
  /** Called when something explodes, with its position in metres. */
  onBlast: (at: THREE.Vector3, size: number) => void = () => {};
  /** The player's nozzle: set the direction to spray, or null. `struck` says whether the water reaches the fire. */
  spray: { id: number; dir: THREE.Vector3 } | null = null; struck = false;
  private puffs: Puffs; private sites = new Map<string, Site>(); private seen = 0; private world?: World; private lights = [0, 1].map(() => new THREE.PointLight('#ff8433', 0, 0, 1.4)); private flash = { t: 9, at: new THREE.Vector3(), size: 1 };
  private burst = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), glowMaterial('#ffe2b0')); private glows = [0, 1, 2, 3].map(() => new THREE.Mesh(new THREE.PlaneGeometry(1, 1), glowMaterial('#ff6a1c'))); private shell = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), shellMaterial());
  private bits = wreckage().map(g => { const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color: '#2b2522', roughness: 0.92, metalness: 0.25, side: THREE.DoubleSide }), 72); m.count = 0; m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m; });
  private jets = [0, 1, 2, 3, 4].map(() => new Jet()); private posts = new Map<string, Post>(); private kit = new Map<string, { group: THREE.Group; hero: HeroMaterial }[]>(); private load = 1; private wind = new THREE.Vector3(3.4, 0, -1.1); private calm = matchMedia('(prefers-reduced-motion: reduce)').matches; private later: { at: number; run: () => void }[] = []; private clock = 0;
  constructor(private o: FxOptions) {
    this.puffs = new Puffs(o.scale, this.wind); this.group.scale.setScalar(o.scale); this.group.add(this.puffs.mesh, this.burst, this.shell, ...this.glows, ...this.bits, ...this.jets.map(j => j.mesh)); this.root.add(this.group, ...this.lights); this.burst.renderOrder = 12; this.shell.renderOrder = 11; this.burst.visible = this.shell.visible = false;
    for (const g of this.glows) { g.visible = false; g.renderOrder = 7; (g.material as THREE.ShaderMaterial).depthTest = o.scale === 1; } this.puffs.thin = o.scale === 1 ? 1 : 0.86; void loadProps();
  }
  quality(q: Quality) { this.load = q.pixels < 1 ? 0.35 : q.pixels < 2 ? 0.7 : 1; this.lights.forEach((l, i) => (l.visible = i < (q.lights > 1 ? 2 : 1))); }
  private reset(w: World) { this.world = w; for (const [k] of this.sites) this.drop(k); this.puffs.clear(); this.later = []; this.flash.t = 9; this.shake = 0; this.seen = w.blasts.at(-1)?.id ?? 0; for (const k of this.kit.keys()) this.pack(k); this.posts.clear(); this.spray = null; }
  private drop(k: string) { const s = this.sites.get(k)!; this.group.remove(s.decal); s.decal.geometry.dispose(); (s.decal.material as THREE.Material).dispose(); this.dock(s); this.sites.delete(k); }
  private dock(s: Site) { if (!s.mend) return; s.mend.rig.dispose(); s.mend.rig.group.parent?.remove(s.mend.rig.group); s.mend = undefined; }
  private key = (d: { machine: number; link: number }) => (d.machine ? `m${d.machine}` : `l${d.link}`);

  /** Work out where the fire sits: points on the unit's own surface, so flames cling to real equipment. */
  private site(w: World, machine: number, link: number, cell: number): Site | null {
    const k = this.key({ machine, link }), old = this.sites.get(k); if (old) { if (link) { const p = this.o.pipe(link, cell); if (p) old.at.copy(p); } return old; }
    const roll = dice(machine || link), points: THREE.Vector3[] = [], seats: THREE.Vector3[] = []; let at: THREE.Vector3, hw = 3, hd = 3, top = 7, pieces: Piece[] = [];
    if (machine) {
      const m = w.byId(machine), s = w.size(unit(m.type), m.rot), a = -m.rot * Math.PI / 2, co = Math.round(Math.cos(a)), si = Math.round(Math.sin(a)), mo = model(m.type), p = (mo.lods?.[2] ?? mo.geo).attributes.position; at = new THREE.Vector3((m.x + s.w / 2) * T, 0, (m.y + s.h / 2) * T); hw = s.w * T / 2; hd = s.h * T / 2; top = mo.top * T;
      for (let i = 0; i < 1400 && points.length < 260; i++) { const j = Math.floor(roll() * p.count), x = p.getX(j) * T, y = p.getY(j) * T, z = p.getZ(j) * T; if (y < 0.4 || y > 2 + top * 0.72 * Math.sqrt(roll())) continue; points.push(new THREE.Vector3(at.x + x * co + z * si, y, at.z - x * si + z * co)); }
      const seat = points[0]?.clone() ?? at.clone(); points.sort((a, b) => a.distanceToSquared(seat) - b.distanceToSquared(seat)); for (let i = 0; i < 4; i++) seats.push(points[Math.floor((i / 4) * points.length)] ?? at);
      const start = new THREE.Vector3(at.x, Math.min(16, top * 0.35), at.z);
      for (let i = 0; i < 46; i++) { let v = new THREE.Vector3(), land = 1; for (let n = 0; n < 7; n++) { const b = roll() * 6.283, h = 7 + roll() * 21, y = 9 + roll() * 17; v = new THREE.Vector3(Math.cos(b) * h, y, Math.sin(b) * h); land = (y + Math.sqrt(y * y + 19.6 * start.y)) / 9.8; const x = start.x + v.x * land, z = start.z + v.z * land; if (!w.machineAt(Math.floor(x / T), Math.floor(z / T))) break; } pieces.push({ from: start, v, land, spin: new THREE.Vector3(roll() * 9 - 4.5, roll() * 9 - 4.5, roll() * 9 - 4.5), size: 0.45 + roll() * roll() * 1.7 }); }
    } else { const p = this.o.pipe(link, cell); if (!p) return null; at = p.clone(); }
    const r = Math.hypot(hw, hd), decal = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), groundMaterial()); decal.position.set(at.x, 0.04, at.z); decal.renderOrder = 2; (decal.material as THREE.ShaderMaterial).uniforms.uSeed.value = roll() * 40; this.group.add(decal);
    const s: Site = { at, hw, hd, top, r, points, seats, decal, owe: {}, pieces, blast: 1e9 }; this.sites.set(k, s); return s;
  }
  /** How many to make this frame at a rate per second. Fractions carry over, so slow frames look the same. */
  private due(s: Site, k: string, rate: number, dt: number) { const n = (s.owe[k] ?? 0) + rate * dt * this.load, i = Math.floor(n); s.owe[k] = n - i; return Math.min(i, 40); }
  private flame(p: THREE.Vector3, size: number, up: number, pow = 1) { this.puffs.add({ k: FLAME, p, v: new THREE.Vector3(rnd(-1, 1), up * rnd(0.6, 1.2), rnd(-1, 1)), life: rnd(0.55, 1.15), s0: size * 0.55, s1: size * rnd(0.9, 1.5), drag: 0.5, lift: 5, pow }); }
  private smoke(p: THREE.Vector3, size: number, up: number, life: number, glow: number, pow = 1) { this.puffs.add({ k: SMOKE, p, v: new THREE.Vector3(rnd(-1.4, 1.4), up * rnd(0.8, 1.2), rnd(-1.4, 1.4)), life: life * rnd(0.8, 1.2), s0: size, s1: size * rnd(3.2, 4.6), drag: 0.28, lift: 1.9, pow, glow }); }
  private embers(p: THREE.Vector3, n: number, v: number) { for (let i = 0; i < n; i++) this.puffs.add({ k: EMBER, p: p.clone(), v: new THREE.Vector3(rnd(-v, v) * 0.6 + 2, rnd(0.4, 1.5) * v, rnd(-v, v) * 0.6), life: rnd(1.2, 3.2), s0: rnd(0.05, 0.11), s1: 0.03, drag: 0.5, lift: -1.5, pow: 1.5 }); }

  private burn(w: World, d: Disaster, s: Site, dt: number) {
    const h = d.heat, big = Math.sqrt(h), wet = d.hose || (d.crew && w.day >= d.crew), v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z), pow = this.o.scale === 1 ? 1 : 1.15;
    if (d.kind === 'gas') {
      const src = s.points.length ? s.points[Math.floor(Math.random() * 14)] : s.at; for (let n = this.due(s, 'g', 26 + 34 * h, dt); n--;) { const a = rnd(0, 6.283), sp = rnd(2, 8) * (0.5 + h); this.puffs.add({ k: GAS, p: v3(src.x + rnd(-2, 2), Math.max(1, Math.min(src.y, 5)) * rnd(0.4, 1), src.z + rnd(-2, 2)), v: v3(Math.cos(a) * sp, rnd(-0.6, 1), Math.sin(a) * sp), life: rnd(7, 13), s0: 2, s1: rnd(8, 14), drag: 0.22, lift: -0.12, pow: 0.5 + 0.7 * h }); }
      for (let n = this.due(s, 'j', 34 * big, dt); n--;) this.puffs.add({ k: GAS, p: src.clone(), v: v3(rnd(5, 13), rnd(2, 8), rnd(-3, 3)), life: rnd(1, 2), s0: 0.4, s1: 4, drag: 1.4, pow: 1.5 }); return;
    }
    if (d.kind === 'jet') { // A roaring horizontal lance, with burning drips pooling on the ground below.
      for (let n = this.due(s, 'f', 120, dt); n--;) { const v = rnd(17, 25) * (0.55 + 0.6 * big); this.puffs.add({ k: FLAME, p: s.at.clone().add(v3(rnd(0, 0.5), rnd(-0.15, 0.15), rnd(-0.15, 0.15))), v: v3(v, rnd(1, 4.5), rnd(-2.2, 2.2)), life: rnd(0.4, 0.85), s0: 0.35, s1: rnd(2, 3.5) * (0.5 + 0.8 * big), drag: 1.1, lift: 9, pow: 1.1 * pow }); }
      for (let n = this.due(s, 'p', 44 * h, dt); n--;) { const a = rnd(0, 6.283), r = Math.sqrt(Math.random()) * 4.5 * big; this.flame(v3(s.at.x + 3 + Math.cos(a) * r, 0.7, s.at.z + Math.sin(a) * r), rnd(1.1, 2) * big + 0.4, 4, pow); }
      for (let n = this.due(s, 's', 11 * big, dt); n--;) this.smoke(s.at.clone().add(v3(rnd(7, 12) * big, rnd(3, 6), rnd(-2, 2))), rnd(1.6, 2.5), 5, 6.5, 1.6); if (Math.random() < dt * 26 * h) this.embers(s.at.clone().add(v3(rnd(1, 6), 1, 0)), 1, 7); return;
    }
    if (d.kind === 'tank') {
      const m = w.byId(d.machine), R = 9.3, y = Math.max(s.top * 0.62, (0.2 + (vol(m.ins[0].m) / 150) * 1.5) * T) + 0.4, spot = (k = 1) => { const a = rnd(0, 6.283), r = Math.sqrt(Math.random()) * R * k; return v3(s.at.x + Math.cos(a) * r, y, s.at.z + Math.sin(a) * r); };
      for (let n = this.due(s, 'f', 150 * (0.3 + 0.7 * big), dt); n--;) { const p = spot(0.35 + 0.65 * big), c = 1 - Math.hypot(p.x - s.at.x, p.z - s.at.z) / R; this.flame(p, rnd(4, 7) * (0.55 + 0.75 * c) * (0.5 + 0.6 * big), 7 + 9 * c * big, pow); }
      for (let n = this.due(s, 's', 15 * big, dt); n--;) this.smoke(spot(0.7).add(v3(1, rnd(5, 10) * big, 0)), rnd(4.4, 6.5), 9, 11, 2.2, 1.1); if (Math.random() < dt * 20 * h) this.embers(spot(), 2, 9);
      if (d.blown) this.pool(s, h, dt, pow); return;
    }
    const use = Math.max(8, Math.floor(s.points.length * (0.18 + 0.82 * h))), pick = () => s.points[Math.floor(Math.random() ** 1.35 * use)] ?? s.at;
    for (let n = this.due(s, 'f', 90 + 230 * h, dt); n--;) { const p = pick(), low = 1 - Math.min(0.6, p.y / s.top); this.flame(p.clone().add(v3(rnd(-0.9, 0.9), rnd(-0.3, 0.6), rnd(-0.9, 0.9))), rnd(2.1, 4.6) * (0.55 + 0.75 * big) * low, 5 + 4 * big, pow); }
    this.pool(s, h * 0.7, dt, pow); for (let n = this.due(s, 's', 7 + 15 * h, dt); n--;) this.smoke(pick().clone().add(v3(rnd(-1, 2), rnd(2, 6), rnd(-1, 1))), rnd(2, 3.6) * (0.6 + 0.6 * big), 6.5, 9.5, 1.9);
    if (Math.random() < dt * 34 * h) this.embers(pick().clone(), 2, 8); if (wet) for (let n = this.due(s, 'w', 16, dt); n--;) this.steam(pick());
  }
  private pool(s: Site, h: number, dt: number, pow: number) { for (let n = this.due(s, 'p', 55 * h, dt); n--;) { const a = rnd(0, 6.283), r = Math.sqrt(Math.random()) * s.r * 0.95 * Math.sqrt(h); this.flame(new THREE.Vector3(s.at.x + Math.cos(a) * r, 0.9, s.at.z + Math.sin(a) * r), rnd(1.2, 2.5), 4.5, pow); } }
  private steam(p: THREE.Vector3) { this.puffs.add({ k: STEAM, p: p.clone(), v: new THREE.Vector3(rnd(-2, 2), rnd(4, 9), rnd(-2, 2)), life: rnd(2, 4), s0: 1.2, s1: rnd(5, 9), drag: 0.6, lift: 1.2, pow: 0.9 }); }

  private play(w: World, b: Blast) {
    const s = this.site(w, b.machine, b.link, b.cell); if (!s) return; const boil = b.kind === 'boilover', k = b.kind === 'flash' ? 0.7 : boil ? 1.35 : 1, c = new THREE.Vector3(s.at.x, boil ? s.top * 0.8 : Math.min(9, s.top * 0.3), s.at.z), v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z), N = (n: number) => Math.round(n * this.load);
    s.blast = b.kind === 'unit' ? 0 : s.blast; this.flash = { t: 0, at: c.clone(), size: k }; this.onBlast(c, k);
    const ball = (at: THREE.Vector3, n: number, v: number, size: number, lift: number, life: number, wide = 1.5) => { for (let i = 0; i < N(n); i++) { const a = rnd(0, 6.283), e = Math.asin(rnd(-0.25, 1)), sp = v * Math.cbrt(rnd(0.1, 1)); this.puffs.add({ k: FIREBALL, p: at.clone().add(v3(Math.cos(a) * wide, rnd(-1, 1), Math.sin(a) * wide)), v: v3(Math.cos(a) * Math.cos(e) * sp, Math.sin(e) * sp + 3, Math.sin(a) * Math.cos(e) * sp), life: life * rnd(0.7, 1.25), s0: size * 0.35, s1: size * rnd(0.8, 1.35), drag: 2.4, lift, pow: 1 }); } };
    if (boil) { // A column of burning oil shoots up, folds over, and rains down around the tank.
      for (let i = 0; i < N(260); i++) { const a = rnd(0, 6.283), r = Math.sqrt(Math.random()) * 7, delay = rnd(0, 1.7); this.puffs.add({ k: FIREBALL, p: v3(c.x + Math.cos(a) * r, c.y, c.z + Math.sin(a) * r), v: v3(Math.cos(a) * rnd(1, 9), rnd(24, 46) * (1 - delay * 0.2), Math.sin(a) * rnd(1, 9)), life: rnd(2.4, 4.6), s0: 3, s1: rnd(7, 13), drag: 0.95, lift: 2.5, pow: 1, delay }); }
      for (let i = 0; i < N(230); i++) { const a = rnd(0, 6.283), sp = rnd(8, 19); this.puffs.add({ k: FIREBALL, p: v3(c.x + Math.cos(a) * 9, c.y + 1, c.z + Math.sin(a) * 9), v: v3(Math.cos(a) * sp, rnd(4, 17), Math.sin(a) * sp), life: rnd(2, 3.4), s0: 1.2, s1: rnd(3, 6), drag: 0.3, lift: -9.5, pow: 1, delay: rnd(0.15, 1.9) }); }
      ball(c.clone().setY(3), 50, 26, 12, 2, 3);
    } else { ball(c, 260, 78 * k, 10.5 * k, 5, 3.4, Math.min(s.hw, s.hd) * 0.7); if (b.kind === 'unit') for (const [t, i] of [[0.34, 1], [0.85, 2], [1.5, 3]]) this.later.push({ at: this.clock + t, run: () => { const p = s.seats[i]?.clone() ?? c; ball(p, 60, 32, 6.5, 5, 2.3); this.embers(p, N(26), 15); this.flash = { t: 0, at: p, size: 0.4 }; this.shake = Math.max(this.shake, 0.35); this.onBlast(p, 0.35); } }); }
    for (let i = 0; i < N(190 * k); i++) { const a = rnd(0, 6.283), sp = rnd(10, 46) * k; this.puffs.add({ k: EMBER, p: c.clone(), v: v3(Math.cos(a) * sp, rnd(2, 38), Math.sin(a) * sp), life: rnd(0.9, 3), s0: rnd(0.07, 0.17), s1: 0.03, drag: 0.7, lift: -9.8, pow: 2 }); }
    for (let i = 0; i < N(76); i++) { const a = (i / N(76)) * 6.283 + rnd(-0.1, 0.1), sp = rnd(26, 44) * k; this.puffs.add({ k: DUST, p: v3(s.at.x + Math.cos(a) * 5, rnd(0.6, 2), s.at.z + Math.sin(a) * 5), v: v3(Math.cos(a) * sp, rnd(0.3, 2.4), Math.sin(a) * sp), life: rnd(2, 3.8), s0: 2, s1: rnd(8, 13), drag: 1.35, lift: 0.5, pow: 0.95, glow: 0.8 }); }
    for (let i = 0; i < N(70); i++) this.puffs.add({ k: SMOKE, p: c.clone().add(v3(rnd(-6, 6), rnd(0, 7), rnd(-6, 6))), v: v3(rnd(-3, 3), rnd(9, 19) * k, rnd(-3, 3)), life: rnd(8, 14), s0: 5 * k, s1: rnd(15, 24) * k, drag: 0.42, lift: 1.4, pow: 1, glow: 2.2, delay: rnd(0.5, 2.8) });
  }
  /** The middle of a fire at the height to aim for, and how far it spreads. */
  seat(w: World, d: Disaster) { const s = this.site(w, d.machine, d.link, d.cell); return s && { at: d.machine ? s.at.clone().setY(Math.min(6, s.top * 0.4)) : s.at.clone(), r: d.machine ? s.r : 3 }; }
  /** Where fire monitors and the engine stand: a clear tile on the camera's side, at a safe distance. */
  post(w: World, d: Disaster, crew = false): Post | null {
    const k = `${this.key(d)}${crew ? 'c' : ''}`, had = this.posts.get(k); if (had) return had; const s = this.site(w, d.machine, d.link, d.cell); if (!s) return null; const other = this.posts.get(this.key(d)), far = (d.machine ? s.r : 5) + 15;
    const clear = (x: number, z: number, r: number) => (this.o.open?.(x, z, r) ?? true) && x > 6 && z > 6 && x < W * T - 6 && z < HT * T - 6 && [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r]].every(([a, b]) => { const i = Math.floor((x + a) / T), j = Math.floor((z + b) / T); return !w.machineAt(i, j) && !w.linkAt(i, j); });
    const shot = (x: number, z: number) => { if (!this.o.solid) return true; const n = Math.ceil(Math.hypot(s.at.x - x, s.at.z - z) / 0.6); for (let i = 2; i < n; i++) { const f = i / n, a = x + (s.at.x - x) * f, b = z + (s.at.z - z) * f; if (Math.abs(a - s.at.x) < s.hw + 2 && Math.abs(b - s.at.z) < s.hd + 2) break; if (this.o.solid(a, 2 + 3 * f, b)) return false; } return true; };
    for (const room of crew ? [5, 4, 3] : [2]) for (const seen of [true, false]) for (const extra of crew ? [0, -4, -8, 5, 10, 16, 22, 28] : [0, -4, -8, 5, 10, 16]) for (let i = 0; i < 24; i++) { const a = Math.PI / 2 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 0.262 + (crew ? 0.8 : 0), r = far + extra, x = s.at.x + Math.cos(a) * r, z = s.at.z + Math.sin(a) * r; if (!clear(x, z, room) || (other && Math.hypot(other.at.x - x, other.at.z - z) < 12) || (seen && !shot(x, z))) continue; const p = { at: new THREE.Vector3(x, 0, z), yaw: Math.atan2(s.at.x - x, s.at.z - z), nozzle: new THREE.Vector3(x, crew ? 3.4 : 1.7, z) }; this.posts.set(k, p); return p; } return null;
  }
  private pack(k: string) { for (const g of this.kit.get(k) ?? []) { this.group.remove(g.group); g.hero.material.dispose(); } this.kit.delete(k); }
  private equip(k: string, name: string, p: Post, turn: number) { if (this.kit.has(k)) return; const truck = name === 'fireengine', mo = truck ? rigs.get(name)?.model : props.get(name); if (!mo?.lods) return; const hero = truck ? sceneryMaterial({ ...mo, lamps: [] }, name, tint('#fff', '#fff', '#fff', '#fff', '#a11c14')) : this.o.surface(mo), me = new THREE.Mesh(mo.lods[this.o.scale === 1 ? 0 : 1], hero.material), g = new THREE.Group(); me.scale.setScalar(T); me.castShadow = me.receiveShadow = true; g.add(me); g.position.copy(p.at); g.rotation.y = p.yaw + turn; this.group.add(g); this.kit.set(k, [{ group: g, hero }]); }
  /** Is a point inside the fire, or the equipment it sits on? */
  private inside(s: Site, machine: boolean, p: THREE.Vector3) { return machine ? Math.abs(p.x - s.at.x) < s.hw * 0.8 && Math.abs(p.z - s.at.z) < s.hd * 0.8 && p.y < s.top * 0.75 : p.distanceTo(s.at) < 4.5 || (Math.hypot(p.x - s.at.x - 2, p.z - s.at.z) < 5 && p.y < s.at.y); }
  /** The fire that water thrown from a point at `v` metres a second would land on, or 0. `drag` slows it, as in the spray of the plant's own monitors. */
  reach(w: World, from: THREE.Vector3, v: THREE.Vector3, drag = 0) { const p = from.clone(); for (let i = 1; i < 260 && p.y >= 0; i++) { const t = i * 0.03, k = t * (1 - drag * t); p.set(from.x + v.x * k, from.y + v.y * k - 4.9 * t * t, from.z + v.z * k); for (const d of w.disasters) { const s = this.sites.get(this.key(d)); if (s && this.inside(s, !!d.machine, p)) return d.id; } } return 0; }
  private water(w: World, cam: THREE.Camera, dt: number) {
    let n = 0; const wanted = new Set<string>(), ortho = (cam as THREE.OrthographicCamera).isOrthographicCamera, eye = ortho ? null : cam.position, facing = new THREE.Vector3(0, 0, 1).applyQuaternion(cam.quaternion); this.struck = false; for (const j of this.jets) { j.on = false; j.mesh.visible = false; }
    const shoot = (s: Site, mach: boolean, from: THREE.Vector3, v: THREE.Vector3) => { const j = this.jets[n++]; if (!j) return false; j.aim(from, v, eye, facing, p => this.inside(s, mach, p)); for (let i = this.due(s, `m${n}`, 110, dt); i--;) this.puffs.add({ k: STEAM, p: from.clone().addScaledVector(v, rnd(0, 0.05)), v: v.clone().multiplyScalar(rnd(0.9, 1)).add(new THREE.Vector3(rnd(-0.7, 0.7), rnd(-0.7, 0.7), rnd(-0.7, 0.7))), life: (j.time + 0.15) * rnd(1, 1.35), s0: 0.16, s1: rnd(1.3, 2.4), drag: 0.05, lift: -9.8, pow: 1 }); for (let i = this.due(s, `d${n}`, 60, dt); i--;) { const t = rnd(0.2, 1); this.puffs.add({ k: DROP, p: from.clone().lerp(j.end, t).setY(Math.max(0.3, from.y + v.y * t * 1.2 - 4 * t * t + rnd(-0.5, 0.5))), v: v.clone().multiplyScalar(0.5).add(new THREE.Vector3(rnd(-2, 2), rnd(-6, 0), rnd(-2, 2))), life: rnd(0.4, 0.9), s0: 0.05, s1: 0.09, lift: -9.8, pow: 0.8 }); } for (let i = this.due(s, `h${n}`, j.hit ? 22 : 10, dt); i--;) this.puffs.add({ k: STEAM, p: j.end.clone().setY(Math.max(0.6, j.end.y)), v: new THREE.Vector3(rnd(-4, 4), j.hit ? rnd(3, 9) : rnd(1, 3), rnd(-4, 4)), life: j.hit ? rnd(1.5, 3.2) : 0.8, s0: 0.8, s1: j.hit ? rnd(5, 9) : 3, drag: 0.8, lift: 0.8, pow: j.hit ? 1 : 0.6 }); return j.hit; };
    for (const d of w.disasters) {
      const s = this.sites.get(this.key(d)), p = this.post(w, d); if (!s || !p) continue; const k = this.key(d); wanted.add(k); this.equip(k, 'monitor', p, 0); const aimed = this.spray?.id === d.id ? this.spray : null;
      if (aimed) { const g = this.kit.get(k)?.[0].group; if (g) g.rotation.y = Math.atan2(aimed.dir.x, aimed.dir.z); this.struck = shoot(s, !!d.machine, p.nozzle.clone().addScaledVector(aimed.dir, 0.7), aimed.dir.clone().multiplyScalar(33)); }
      if (d.crew && w.day >= d.crew) { const sent = this.o.engine?.(d); if (sent === null) continue; const q = sent ? null : this.post(w, d, true); if (!sent && !q) continue; if (q) { wanted.add(k + 'c'); this.equip(k + 'c', 'fireengine', q, Math.PI / 2); } for (const o of [-1.4, 1.4]) { const from = q ? q.nozzle.clone().add(new THREE.Vector3(Math.cos(q.yaw) * o, 0, -Math.sin(q.yaw) * o)) : sent!.clone(), to = (s.seats[o > 0 ? 1 : 0] ?? s.at).clone(); to.y = Math.min(to.y, 12) + 1.5 * Math.sin(this.clock * 1.3 + o); const t = from.distanceTo(to) / 24, v = to.sub(from).divideScalar(t); v.y += 4.9 * t; shoot(s, !!d.machine, from, v); } }
    }
    for (const k of [...this.kit.keys()]) if (!wanted.has(k)) { this.pack(k); this.posts.delete(k); }
  }
  private litter(w: World) {
    const n = [0, 0, 0], o = new THREE.Object3D(), e = new THREE.Euler(); for (const [k, s] of this.sites) { if (k[0] !== 'm') continue; const m = w.machines.find(m => m.id === +k.slice(1)); if (!m || m.damage < 0.95 || m.type === 'tank') continue;
      s.pieces.forEach((p, i) => { if (i / s.pieces.length < m.mend) return; const j = i % 3, t = Math.min(s.blast, p.land), slide = Math.min(0.5, Math.max(0, s.blast - p.land)); if (n[j] >= 72) return; o.position.copy(p.from).addScaledVector(p.v, t); o.position.y = Math.max(0.12 * p.size, p.from.y + p.v.y * t - 4.9 * t * t) + (slide < 0.5 ? Math.sin(slide * 6.283) * 0.6 : 0); o.position.x += p.v.x * slide * 0.25; o.position.z += p.v.z * slide * 0.25; const f = t + slide * 0.5; e.set(p.spin.x * f, p.spin.y * f, p.spin.z * f); o.quaternion.setFromEuler(e); if (slide > 0) o.quaternion.slerp(new THREE.Quaternion().setFromAxisAngle(UP, p.spin.y), slide * 1.9); o.scale.setScalar(p.size); o.updateMatrix(); this.bits[j].setMatrixAt(n[j]++, o.matrix);
        if (i < 14 && t < p.land && t > 0.03 && Math.random() < 0.55) { this.flame(o.position.clone(), 0.9, 1, 0.9); if (i < 9) this.smoke(o.position.clone(), 0.8, 1, 2.2, 1.2, 0.8); } }); }
    this.bits.forEach((b, i) => { b.count = n[i]; b.instanceMatrix.needsUpdate = true; });
  }
  /** Give a unit's surface its soot, heat, and repair line. */
  paint(w: World, m: Machine, u: HeroMaterial['uniforms']) { const d = burning(w, m), s = this.sites.get(`m${m.id}`); u.uScorch.value = d?.kind === 'gas' && m.damage < 0.2 ? 0 : m.damage; const hot = d && d.kind !== 'gas' ? d.heat : 0; u.uHeat.value += (hot - u.uHeat.value) * (hot > u.uHeat.value ? 0.1 : 0.006); u.uMend.value = m.mend > 0 && s?.mend ? s.mend.line.value / this.o.scale : -1; }
  /** Fire and gas felt at a point, 0 to 1, for the person walking there. */
  exposure(w: World, p: { x: number; y: number; z: number }) { let heat = 0, gas = 0, roar = 0; for (const d of w.disasters) { const s = this.sites.get(this.key(d)); if (!s) continue; const e = Math.hypot(Math.max(0, Math.abs(p.x - s.at.x) - (d.machine ? s.hw : 0)), Math.max(0, Math.abs(p.z - s.at.z) - (d.machine ? s.hd : 0))); if (d.kind === 'gas') gas = Math.max(gas, d.heat * (1 - e / 26)); else heat = Math.max(heat, d.heat * (1 - e / 13)); roar = Math.max(roar, d.heat / (1 + e / 22)); } return { heat, gas, roar }; }

  /** Call every frame before drawing. `dt` is 0 while the game is paused, which freezes the fire in place. */
  update(w: World, dt: number, cam: THREE.Camera, day: number) {
    if (w !== this.world) this.reset(w); this.clock += dt; const k = this.o.scale;
    for (const b of w.blasts) if (b.id > this.seen) { this.seen = b.id; if (w.tick - b.t < 60) this.play(w, b); }
    for (const l of this.later.filter(l => l.at <= this.clock)) l.run(); this.later = this.later.filter(l => l.at > this.clock);
    const keep = new Set<string>(); let lit: { s: Site; heat: number; y: number }[] = [];
    for (const d of w.disasters) { const s = this.site(w, d.machine, d.link, d.cell); if (!s) continue; keep.add(this.key(d)); if (dt) this.burn(w, d, s, dt); if (d.kind !== 'gas') lit.push({ s, heat: d.heat, y: d.kind === 'tank' ? s.top + 5 : d.machine ? Math.min(14, s.top * 0.45) : s.at.y + 2 }); }
    for (const m of w.machines) {
      if (m.damage <= 0) continue; const s = this.site(w, m.id, 0, 0)!; keep.add(`m${m.id}`); s.blast += dt; const on = burning(w, m);
      if (!on && m.damage > 0.3 && m.mend <= 0 && dt) for (let n = this.due(s, 'z', 15 * m.damage, dt); n--;) this.smoke((s.points[Math.floor(Math.random() * 3) * 27] ?? s.at).clone(), 0.9, 2.6, 6.5, 0, 0.3);
      if (m.mend > 0 && !s.mend) { const line = { value: 0 }, rig = this.o.drones(m, line); s.mend = { rig, line }; this.root.add(rig.group); } if (s.mend) { if (m.mend > 0) s.mend.rig.update(m.mend, this.clock, dt > 0); else this.dock(s); }
    }
    for (const [id, s] of [...this.sites]) {
      const m = id[0] === 'm' ? w.machines.find(m => m.id === +id.slice(1)) : undefined, d = w.disasters.find(d => this.key(d) === id); if (!keep.has(id) && s.blast < 12) keep.add(id); if (!keep.has(id) || (id[0] === 'm' && !m)) { this.drop(id); continue; }
      const u = (s.decal.material as THREE.ShaderMaterial).uniforms, fire = d && d.kind !== 'gas' ? d.heat : 0, spill = d?.kind === 'tank' ? (d.blown ? 1 : 0) : 1; u.uBurn.value = Math.max(m ? m.damage * (1 - m.mend) : 0, fire); u.uPool.value += (fire * spill * (m ? 0.62 : 0.75) - u.uPool.value) * Math.min(1, dt * 1.5); s.decal.scale.setScalar((m ? s.r : 6) * (m && m.damage > 0.95 ? 3.4 : 2.7)); s.decal.position.x = s.at.x + (m ? 0 : 2); s.decal.position.z = s.at.z;
    }
    this.water(w, cam, dt); this.litter(w); this.puffs.update(dt, cam);
    // Light: the two biggest fires, or the flash of an explosion, light the plant around them.
    lit = lit.sort((a, b) => b.heat * b.s.r - a.heat * a.s.r); const f = this.flash; f.t += dt; const pop = Math.exp(-f.t * 5) * f.size, glow = Math.exp(-f.t * 0.95) * f.size, unitless = k === 1 ? 1 : 0.052;
    this.lights.forEach((l, i) => { const q = lit[i], flick = 0.82 + 0.1 * Math.sin(this.clock * 17 + i * 3) + 0.08 * Math.sin(this.clock * 41 + i); let e = q ? q.heat * flick * (q.s.r > 8 ? 1500 : 620) * (1 - 0.72 * day) : 0; if (q) l.position.set(q.s.at.x + 1, q.y, q.s.at.z + q.s.hd * 0.7).multiplyScalar(k); if (i === 0 && glow > 0.02) { e = Math.max(e, glow * 3400 * (1 - 0.55 * day) + pop * 7000 * (1 - 0.6 * day)); l.position.copy(f.at).setY(f.at.y + 12).multiplyScalar(k); } l.color.set(pop > 0.25 ? '#ffd9a0' : '#ff8433'); l.intensity = e * unitless; l.distance = 190 * k; });
    this.glows.forEach((g, i) => { const q = lit[i]; g.visible = !!q; if (!q) return; g.position.set(q.s.at.x, q.y + 3, q.s.at.z); g.quaternion.copy(cam.quaternion); g.scale.setScalar((q.s.r * 2.2 + 14) * (0.6 + 0.6 * q.heat) * 1.8); (g.material as THREE.ShaderMaterial).uniforms.uPower.value = q.heat * (0.10 + 0.34 * (1 - day)) * (0.94 + 0.06 * Math.sin(this.clock * 13)); });
    this.burst.visible = pop > 0.01; if (pop > 0.01) { this.burst.position.copy(f.at); this.burst.quaternion.copy(cam.quaternion); this.burst.scale.setScalar(430 * Math.sqrt(f.size)); (this.burst.material as THREE.ShaderMaterial).uniforms.uPower.value = pop * (this.calm ? 0.3 : 0.95); }
    const wave = f.t / 0.75; this.shell.visible = wave < 1 && f.size > 0.5; if (this.shell.visible) { this.shell.position.copy(f.at).setY(0); this.shell.scale.setScalar(8 + 130 * f.size * (1 - (1 - wave) ** 1.6)); (this.shell.material as THREE.ShaderMaterial).uniforms.uFade.value = 0.85 * (1 - wave) ** 1.5; }
    if (f.t === dt) this.shake = Math.max(this.shake, f.size); this.shake *= Math.exp(-dt * 1.9);
  }
  /** Push the camera around after a blast. Falls off with distance, and stays still for people who ask for less motion. */
  rattle(cam: THREE.Camera, dist: number) { if (this.shake < 0.01 || this.calm) return; const a = (this.shake ** 1.4 * 1.1) / (1 + dist / 45), t = this.clock * 34, r = new THREE.Vector3(Math.sin(t) + Math.sin(t * 1.7 + 1), Math.sin(t * 1.23 + 2) + Math.sin(t * 2.1), 0).multiplyScalar(a * 0.5 * this.o.scale).applyQuaternion(cam.quaternion); cam.position.add(r); cam.rotateZ(Math.sin(t * 0.9) * a * (this.o.scale === 1 ? 0.018 : 0.003)); cam.updateMatrixWorld(); }
  get epicentre() { return this.flash.at; }
}
