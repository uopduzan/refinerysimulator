/** Everything on the site that is not a refinery unit: buildings, tanks, trees, signs, ships. Drawn in groups of the same thing, so thousands are cheap. */
import * as THREE from 'three';
import info from '../../assets/scenery.json';
import { bytes, heroes, readHero } from '../render/hero';
import type { HeroMaterial } from '../render/hero';
import type { Model } from '../render/models';
import type { Quality } from '../render/quality';
import { shared } from '../render/shaders';
import { W } from '../sim/world';
import { TILE, asset, siteMaterial } from './asset';
import type { Rung } from './asset';
import type { Placed, Site, Solid } from './body';
import { FAR_BANK, WATER, height } from './ground';
import { EQUIPMENT } from './equipment';
import { Item, JETTY, Layout, PAD, PYLONS, RAIL, SHORE, rnd } from './layout';

const FILES = Object.fromEntries(Object.entries(import.meta.glob<string>('../../assets/scenery/*.glbz', { query: '?url', import: 'default', eager: true })).map(([p, url]) => [p.slice(p.lastIndexOf('/') + 1, -5), url]));
export const props = new Map<string, Model>(), INFO = info as unknown as Record<string, { w: number; d: number; solid: boolean; ladders: Rung[] }>;
export async function loadScenery() { await Promise.all(Object.entries(FILES).map(async ([n, url]) => { try { props.set(n, await readHero(await bytes(url))); } catch (e) { console.warn(`Scenery ${n} could not be loaded`, e); } })); }
/** Work out what each thing is like to bump into, one at a time while nothing else happens, so walking in for the first time is quick. */
export function warm() { const todo = [...props].filter(([n]) => !SOFT.has(n) && !POSTS[n] && n !== 'fence'), next = () => { const q = todo.pop(); if (!q) return; asset(q[0], q[1], INFO[q[0]].ladders); setTimeout(next, 30); }; setTimeout(next, 200); }

/** What you see when you look at something. */
export const ABOUT: Record<string, [string, string]> = {
  bigtank: ['Crude storage tank', 'Holds about 9,000 cubic metres. The low wall around it catches a spill.'], midtank: ['Product tank', 'Finished fuel waits here before it is shipped.'], daytanks: ['Day tanks', 'Small tanks with additives and dye for finished fuel.'], sphere: ['LPG sphere', 'Propane and butane stay liquid under pressure. A ball is the strongest shape for that.'], bullets: ['LPG bullets', 'Pressure vessels for liquid gas.'],
  cooling: ['Cooling tower', 'Fans pull air through falling water. The plume is clean water vapor, not smoke.'], substation: ['Electrical substation', 'Steps grid power down for pumps and compressors.'], control: ['Control room', 'Built to survive a blast. Operators run the whole plant from here.'], office: ['Office and laboratory', 'Samples from every unit are tested here around the clock.'], warehouse: ['Warehouse', 'Spare pumps, valves, and gaskets.'], workshop: ['Workshop', 'Pumps and exchangers come here for repair.'], firehouse: ['Fire station', 'Large refineries have their own fire crew.'], firewater: ['Firewater pumps', 'Feeds every hydrant and monitor on the site.'],
  clarifier: ['Water treatment', 'Oil and sludge settle out before the water leaves the site.'], laydown: ['Laydown yard', 'Pipe and parts for the next project.'], trailers: ['Contractor office', 'Home of the maintenance crew.'], skid: ['Metering skid', 'Measures and boosts flow.'], chemicals: ['Chemical injection', 'Tiny doses that stop corrosion and foam.'], analyzer: ['Analyzer shelter', 'Instruments test the product every few minutes.'], crane: ['Mobile crane', 'Lifts exchangers and columns into place.'], scaffold: ['Scaffold', 'Somebody is working above.'],
  pumpset: ['Feed pump', 'Pushes oil into the unit beside it. If it trips, start it from the post on its south side.'], burnerpanel: ['Burner panel', 'Lights the furnace of the unit beside it and watches the flames.'], pickup: ['Pickup truck', 'How the crew gets around.'], car: ['Parked car', 'Somebody is on shift.'], forklift: ['Forklift', 'Moves drums and pallets around the yard.'],
  jetty: ['Marine jetty', 'Loading arms swing over and lock onto the ship.'], railcar: ['Rail tank cars', 'Carry fuel inland.'], fireengine: ['Fire engine', 'Carries foam, because water alone does not stop burning oil.'], tanker: ['Tanker truck', 'Carries about 35,000 litres.'], gatehouse: ['Gatehouse', 'Everyone signs in.'], pylon: ['Power line', 'Connects the plant to the grid.'],
};

for (const e of EQUIPMENT) ABOUT[e.id] ??= [e.name, e.about];
const LEAFY = new Set(['oak', 'oak2', 'pine', 'shrub', 'reeds']), CARS = new Set(['pickup', 'car', 'carred', 'tanker', 'fireengine', 'forklift', 'crane']);
const CUT = /* glsl */`float leafCut(vec2 m,vec3 n){ if(m.x>2.) return 1.; vec2 q=m-.5; return 1.15-length(q)*2.1+(n3(vec3(m*8.,dot(n,vec3(13.,37.,71.))*9.))-.5)*1.9; }`;
const SWAY = /* glsl */`if(surf.z>12.5&&surf.z<13.5){ float t=uTime*1.3+position.x*3.+position.z*2.; transformed.x+=sin(t)*.006*(1.+position.y); transformed.z+=cos(t*.8)*.005*(1.+position.y); }`;
/** Colors a person or vehicle can change: skin, coveralls, hair, hard hat, and paint. Then headlights, brakes, and beacon. */
export interface Tints { uTint: { value: THREE.Color[] }; uSignal: { value: THREE.Vector3 } }
export const tint = (...c: string[]): Tints => ({ uTint: { value: ['#fff', '#fff', '#fff', '#fff', '#fff'].map((w, i) => new THREE.Color(c[i] ?? w)) }, uSignal: { value: new THREE.Vector3(1, 0, 0) } });
const PLAIN = tint();
/** Paint for parked cars, chosen by where they stand. */
const PAINTS = /* glsl */`vec3 paintAt(vec2 p){ float h=fract(sin(dot(floor(p*2.),vec2(12.99,78.23)))*4375.5)*8.; return h<1.?vec3(.55,.56,.55):h<2.?vec3(.022,.024,.027):h<3.?vec3(.30,.31,.32):h<4.?vec3(.016,.05,.13):h<5.?vec3(.28,.018,.014):h<6.?vec3(.09,.10,.11):h<7.?vec3(.62,.60,.54):vec3(.03,.09,.06); }`;
/** Surfaces only people and vehicles have. */
const RIG = /* glsl */`if(k==18){ c*=uTint[0]*(.93+.14*n3(vP*42.))*(.97+.06*n3(vP*260.)); sRough=.52; sGlow=c*vec3(.10,.028,.014)*uDay; }
        else if(k==19){ float th=n3(vP*420.); c*=uTint[1]*(.88+.16*n3(vP*3.1))*(.92+.16*th); sRough=.93; sBump=px<.004?(th-.5)*.0006:0.; }
        else if(k==20){ c*=uTint[2]*(.55+.9*n3(vP*vec3(230.,34.,230.))); sRough=.55; }
        else if(k==21){ c*=uTint[3]; sRough=.30+.12*mid; }
        else if(k==22){ sRough=.06; }
        else if(k==23){ float th=n3(vP*380.); c*=.9+.2*th; sRough=.88; sBump=px<.004?(th-.5)*.0005:0.; }
        else if(k==24){ vec2 g=vP.xy*260.; sRough=.32; sMetal=.25; c*=.9+.1*step(.5,fract(g.x+g.y)); sGlow=c*.10*(1.-uDay); }
        else if(k==25){ c*=uTint[4]*vPaint; sRough=.20+.10*mid; float mud=smoothstep(.95,.2,vP.y)*smoothstep(.38,.7,f3(vP*2.6+4.)); c=mix(c,vec3(.23,.18,.125),mud*.42); sRough=mix(sRough,.9,mud*.7); }
        else if(k==26){ sRough=.18; sGlow=c*((1.-uDay)*.9+uSignal.y*3.2); }
        else if(k==27){ sMetal=1.; sRough=.13+.14*mid; }
        else if(k==28){ sRough=.08; sGlow=c*((1.-uDay)*5.*uSignal.x+.12); }
        else if(k==29){ sRough=.15; sGlow=c*uSignal.z*4.5*step(.5,fract(uTime*1.7+floor(vP.z*2.6+.5)*.5)); }
        else if(k==30){ c=vec3(.012,.018,.02); sRough=.04; }
        else `;
export function sceneryMaterial(m: Model, name: string, tints?: Tints): HeroMaterial {
  const h = siteMaterial(m), base = h.material.onBeforeCompile, leafy = LEAFY.has(name), glow = CARS.has(name) ? 0 : 1; if (leafy) h.material.side = THREE.DoubleSide;
  h.material.onBeforeCompile = (s, r) => {
    base.call(h.material, s, r); s.uniforms.uWindow = { value: glow }; Object.assign(s.uniforms, tints ?? PLAIN); const swap = (a: string, b: string) => { if (!s.fragmentShader.includes(a)) throw new Error('The unit shader changed: ' + a); s.fragmentShader = s.fragmentShader.replace(a, b); };
    s.vertexShader = s.vertexShader.replace('uniform float uSpin;', 'uniform float uSpin,uTime;').replace('vP=position*8.;', SWAY + 'vP=position*8.; vPaint=vec3(1.);\n#ifdef USE_INSTANCING\nvPaint=paintAt(instanceMatrix[3].xz);\n#endif\n').replace('varying vec3 vP,vNo;', 'varying vec3 vP,vNo; flat varying vec3 vPaint;' + PAINTS);
    swap('void surface(inout vec3 c){', `uniform float uWindow; uniform vec3 uTint[5],uSignal; flat varying vec3 vPaint; ${CUT}\nvoid surface(inout vec3 c){`); swap('if(k!=8&&k!=9&&k!=1&&k!=6&&k!=3){', 'if(k<11&&k!=8&&k!=9&&k!=1&&k!=6&&k!=3){'); swap('if(k!=9&&k!=8){ c=mix(c,vec3(.36', 'if(k!=9&&k!=8&&(k<11||(k>13&&k<18))){ c=mix(c,vec3(.36');
    swap('float grime=', RIG + /* glsl */`if(k==11){ sRough=.05; c*=.55; sBump=0.; if(up<.5&&uWindow>.5) sGlow=vec3(1.,.66,.34)*.42*(1.-uDay)*step(.42,h13(floor(vP*vec3(.45,.6,.45))+3.)); else if(up>.5){ sRough=.12; sBump=(n3(vec3(vP.xz*2.2,uTime*.5))-.5)*.02; } }
        else if(k==12){ float row=seam(vP.y*9.,.2); sRough=.2; sGlow=c*(1.1+1.4*row*step(.35,h13(floor(vec3(vP.x*5.,vP.y*9.,floor(uTime*.4)))))); c*=.2; }
        else if(k==13){ if(leafCut(vM,vNo)<.5) discard; c*=(.62+.75*n3(vec3(vM*9.,3.)))*(.75+.5*big); sRough=.85; }
        else if(k==14){ c*=.45+1.*f3(vec3(vP.x*7.,vP.y*1.2,vP.z*7.)); sRough=.95; }
        else if(k==15){ sRough=.32+.12*mid; c*=.94+.1*mid; }
        else if(k==16){ c*=.45+.55*mid+.55*n3(vP*8.)+.25*(fine-.5); sRough=.97; sBump=(n3(vP*8.)-.5)*.03; }
        else if(k==17){ sRough=.8; c*=.85+.3*fine; }
        float grime=`);
    if (leafy) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif(vC>12.5&&vC<13.5) normal*=faceDirection;');
  };
  h.material.customProgramCacheKey = () => 'scenery' + (leafy ? 'leaf' : ''); return h;
}
function leafShadow() {
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }); d.onBeforeCompile = s => {
    s.uniforms.uTime = shared.uTime; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 surf; uniform float uTime; varying vec2 vM; varying vec3 vNo; flat varying float vC;').replace('#include <begin_vertex>', `#include <begin_vertex>\nvM=uv*128.; vNo=normal; vC=surf.z; ${SWAY}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vM; varying vec3 vNo; flat varying float vC; float h13(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); } float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); } ${CUT}`).replace('#include <map_fragment>', '#include <map_fragment>\nif(vC>12.5&&vC<13.5&&leafCut(vM,vNo)<.5) discard;');
  }; return d;
}

/** All copies of one model, sorted into three detail levels by distance. */
class Pool {
  mat: HeroMaterial; meshes: THREE.InstancedMesh[] = []; n = 0; private pos = new Float32Array(0); private mats = new Float32Array(0); radius: number; private cap = 0;
  constructor(public name: string, private model: Model, private parent: THREE.Object3D) { this.mat = sceneryMaterial(model, name); model.lods![0].computeBoundingSphere(); const s = model.lods![0].boundingSphere!; this.radius = (s.center.length() + s.radius) * TILE; }
  set(items: Item[], y: (i: Item) => number) {
    this.n = items.length; this.pos = new Float32Array(this.n * 4); this.mats = new Float32Array(this.n * 16); const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
    items.forEach((it, i) => { const s = it.scale ?? 1, h = y(it); this.pos.set([it.x, h, it.z, this.radius * s], i * 4); m.compose(new THREE.Vector3(it.x, h, it.z), q.setFromAxisAngle(up, it.turn), new THREE.Vector3(TILE * s, TILE * s, TILE * s)).toArray(this.mats, i * 16); });
    if (this.n > this.cap) { this.dispose(); this.cap = Math.ceil(this.n * 1.3) + 4; this.meshes = this.model.lods!.map((g, i) => { const me = new THREE.InstancedMesh(g, this.mat.material, this.cap); me.frustumCulled = false; me.castShadow = i < 2 && this.radius > 0.6; me.receiveShadow = true; if (LEAFY.has(this.name)) me.customDepthMaterial = leafShadow(); this.parent.add(me); return me; }); }
  }
  sort(cam: THREE.Vector3, planes: THREE.Plane[], q: Quality) {
    const k = Math.max(0.16, Math.min(1, this.radius / 14)), d0 = (q.detail * 0.3 * k) ** 2, d1 = (q.detail * k) ** 2, end = Math.min(q.haze * 1.25, this.radius * (q.detail > 200 ? 260 : q.detail > 60 ? 170 : 100)) ** 2, c = [0, 0, 0], p = this.pos;
    for (let i = 0; i < this.n; i++) {
      const x = p[i * 4], y = p[i * 4 + 1], z = p[i * 4 + 2], r = p[i * 4 + 3], d = (x - cam.x) ** 2 + (z - cam.z) ** 2; if (d > end) continue;
      if (d > (r + 45) ** 2) { let out = false; for (const f of planes) if (f.normal.x * x + f.normal.y * y + f.normal.z * z + f.constant < -r - 3) { out = true; break; } if (out) continue; }
      const l = d < d0 ? 0 : d < d1 ? 1 : 2; (this.meshes[l].instanceMatrix.array as Float32Array).set(this.mats.subarray(i * 16, i * 16 + 16), c[l]++ * 16);
    }
    this.meshes.forEach((me, i) => { me.count = c[i]; me.visible = c[i] > 0; if (c[i]) { me.instanceMatrix.clearUpdateRanges(); me.instanceMatrix.addUpdateRange(0, c[i] * 16); me.instanceMatrix.needsUpdate = true; } });
  }
  dispose() { for (const m of this.meshes) { this.parent.remove(m); m.dispose(); } this.meshes = []; }
}

/** Things that never move: the railway, power line, jetty, ship, far shore, and the plants on the skyline. */
function backdrop(): Item[] {
  const o: Item[] = [], put = (name: string, x: number, z: number, turn = 0, scale = 1) => o.push({ name, x, z, turn, scale }), rz = (RAIL + 0.5) * TILE, jx = (JETTY + 0.5) * TILE, jz = SHORE + 46;
  for (let x = -PAD * TILE - 300; x < (W + PAD) * TILE + 300; x += 16) put('track', x + 8, rz); for (let i = 0; i < 14; i++) put('railcar', 250 + i * 15.6, rz); for (let x = -PAD * TILE - 200; x < (W + PAD) * TILE + 300; x += 130) put('pylon', x, (PYLONS + 0.5) * TILE);
  put('jetty', jx, jz); put('ship', jx - 10, jz + 21.7); put('watertower', -150, 60); put('ship', -420, SHORE + 210, 0.06);
  for (let x = -250; x < W * TILE + 250; x += 5) { const r = rnd(x, 3), z = SHORE + 3 + r * 6; if (Math.abs(x - jx) < 12) continue; if (rnd(x, 4) < 0.55) put('reeds', x + r * 4, z, r * 6, 0.8 + r * 0.6); else if (rnd(x, 5) < 0.3) put('rock', x, z, r * 6, 0.6 + r); }
  for (let x = -900; x < 1700; x += 16) for (let j = 0; j < 2; j++) { const r = rnd(x, j, 6); if (r < 0.62) put(r < 0.3 ? 'oak' : 'pine', x + r * 14, FAR_BANK + 30 + j * 26 + r * 20, r * 60, 0.9 + r * 0.6); }
  const types = ['cdu', 'fcc', 'reformer', 'alky', 'vacuum', 'hydrotreater', 'flare', 'gasplant'].filter(t => heroes.get(t)?.lods); for (const [cx, cz, s] of [[60, FAR_BANK + 110, 1], [900, FAR_BANK + 150, 2], [1500, 150, 3]]) for (let i = 0; i < 9; i++) { if (types.length) put('unit:' + types[(i * 3 + s) % types.length], cx + (i % 5) * 62 - 124, cz + Math.floor(i / 5) * 55, (Math.floor(rnd(i, s, 9) * 4) * Math.PI) / 2); put(i % 3 ? 'bigtank' : 'sphere', cx + i * 44 - 180, cz - 38 + (i % 2) * 10); }
  return o;
}
const ground = (i: Item) => (i.name === 'ship' ? WATER : i.name === 'jetty' ? -3 : i.name.startsWith('unit:') || LEAFY.has(i.name) || i.name === 'rock' || i.name === 'pylon' ? height(i.x, i.z) : i.z > FAR_BANK ? height(i.x, i.z) : 0);
/** Simple blocks for things that are not worth a detailed shape: half width and height. */
const POSTS: Record<string, [number, number]> = { oak: [0.32, 4], oak2: [0.35, 4], pine: [0.22, 9], streetlight: [0.1, 9], hydrant: [0.2, 1], speedlimit: [0.05, 2.4], rock: [0.9, 0.8], bollard: [0.12, 1] }, SOFT = new Set(['shrub', 'reeds', 'cone', 'track', 'ship', 'watertower']);

export class Scenery {
  group = new THREE.Group(); private pools = new Map<string, Pool>(); private still = backdrop(); lamps: THREE.Vector3[] = []; stacks: { at: THREE.Vector3; power: number }[] = []; items: Item[] = []; private view = new THREE.Matrix4(); private dirty = true;
  /** Put the plan on the site: pictures here, and shapes to bump into in `site`. */
  lay(l: Layout, site: Site) {
    this.items = [...l.items.filter(i => props.has(i.name)), ...this.still.filter(i => props.has(i.name) || i.name.startsWith('unit:'))]; const by = new Map<string, Item[]>(); this.lamps = []; this.stacks = []; this.dirty = true;
    for (const it of this.items) {
      (by.get(it.name) ?? by.set(it.name, []).get(it.name)!).push(it); const m = props.get(it.name); if (!m) continue; const co = Math.cos(it.turn), si = Math.sin(it.turn), y = ground(it), at = (p: number[]) => new THREE.Vector3(it.x + (p[0] * co + p[2] * si) * TILE, y + p[1] * TILE, it.z + (-p[0] * si + p[2] * co) * TILE);
      for (const q of m.lamps) this.lamps.push(at(q)); for (const q of m.stacks) this.stacks.push({ at: at(q), power: it.name === 'cooling' ? 2.6 : 0.3 }); if (SOFT.has(it.name) || it.z > SHORE + 60) continue;
      const post = POSTS[it.name]; if (post) { const s: Solid = { x: it.x, z: it.z, hw: post[0] * (it.scale ?? 1), hd: post[0] * (it.scale ?? 1), y0: y, y1: y + post[1] }; site.solids.push(s); continue; }
      if (it.name === 'fence') { const across = Math.abs(co) > 0.5; site.solids.push({ x: it.x, z: it.z, hw: across ? 4 : 0.06, hd: across ? 0.06 : 4, y0: 0, y1: 3.2 }); continue; }
      const as = asset(it.name, m, INFO[it.name].ladders), b = m.lods![0].boundingBox!, p: Placed = { shape: as.shape, x: it.x, z: it.z, co, si, y, name: it.name, r: Math.hypot(Math.max(-b.min.x, b.max.x), Math.max(-b.min.z, b.max.z)) * TILE + 0.5 }; site.units.push(p);
      for (const q of as.ladders) { const turn = (v: { x: number; y: number; z: number } | null) => v && { x: it.x + v.x * co + v.z * si, y: v.y + y, z: it.z - v.x * si + v.z * co }, c = turn({ x: q.x, y: 0, z: q.z })!; site.ladders.push({ x: c.x, z: c.z, y0: q.y0 + y, y1: q.y1 + y, nx: q.nx * co + q.nz * si, nz: -q.nx * si + q.nz * co, up: turn(q.up), down: turn(q.down) }); }
    }
    for (const [n, p] of this.pools) if (!by.has(n)) p.set([], ground);
    for (const [n, list] of by) { let p = this.pools.get(n); if (!p) { const m = n.startsWith('unit:') ? heroes.get(n.slice(5)) : props.get(n); if (!m?.lods) continue; this.pools.set(n, (p = new Pool(n, m, this.group))); } p.set(list, ground); }
  }
  refresh() { this.dirty = true; }
  frame(cam: THREE.PerspectiveCamera, dt: number, running: boolean, q: Quality) {
    for (const n of ['cooling']) { const p = this.pools.get(n); if (p && running) p.mat.uniforms.uSpin.value += dt * 4; }
    let moved = this.dirty; for (let i = 0; i < 16 && !moved; i++) if (Math.abs(cam.matrixWorld.elements[i] - this.view.elements[i]) > (i > 11 ? 0.4 : 0.02)) moved = true; if (!moved) return; this.dirty = false; this.view.copy(cam.matrixWorld);
    const f = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); for (const p of this.pools.values()) p.sort(cam.position, f.planes, q);
  }
  /** Sagging wires between the towers. */
  wires() { const a: number[] = [], z0 = (PYLONS + 0.5) * TILE, xs = this.still.filter(i => i.name === 'pylon').map(i => i.x); for (let i = 1; i < xs.length; i++) for (const [y, l] of [[23.8, 8.5], [29.8, 7], [35.8, 5.5]]) for (const s of [-1, 1]) for (let k = 0; k < 10; k++) for (const t of [k / 10, (k + 1) / 10]) a.push(xs[i - 1] + (xs[i] - xs[i - 1]) * t, y + height(xs[i - 1], z0) * (1 - t) + height(xs[i], z0) * t - 16 * t * (1 - t), z0 + s * l); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#2a2c2e' })); }
}
