/** The plant at full size, seen by someone walking through it. Draws the same World as the blueprint. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { Construction, printable } from '../render/construct';
import { DisasterFx, Post as FirePost } from '../render/disaster';
import { HeroMaterial, skyEnvironment, tankRoof } from '../render/hero';
import { model } from '../render/models';
import { QUALITY, Quality } from '../render/quality';
import { NOISE, coreMaterial, flameMaterial, glowMaterial, pipeMaterial, shared } from '../render/shaders';
import { Disaster, describeDisaster } from '../sim/disaster';
import { describe, vol } from '../sim/material';
import { unit } from '../sim/units';
import { CREW_DAYS, FIRED, HT, Incident, Link, Machine, PUMPED, W, World } from '../sim/world';
import { Body, Input, Site } from './body';
import { PORT_Y, TILE, asset, metres, siteMaterial } from './asset';
import { Ground, height } from './ground';
import { Gate, Jet, Pole, Wall } from './interact';
import { Item, Layout, PAD, SHORE, at as tileAt, inside, plan } from './layout';
import type { Clip } from './motion';
import { Person } from './people';
import { ABOUT, Scenery, sceneryMaterial } from './scenery';
import { Call, DRAG, Post, SPEED, Traffic } from './traffic';
import { LIFT } from './vehicle';

const LOW = 5.4, HIGH = 7.4, REACH = 1.15, PR = 0.26, D = [[1, 0], [0, 1], [-1, 0], [0, -1]];
/** Height of the valve handwheels. */
const WHEEL = 1.72;
const LEVEL: Record<string, string> = { ok: '#5bff4a', warn: '#ffb02e', bad: '#ff3b25', idle: '#8f8b80' };
interface MView { group: THREE.Group; body: THREE.Mesh; cores: THREE.Mesh[]; beacon: THREE.MeshBasicMaterial; roof?: THREE.Mesh; flame?: THREE.Mesh; glow?: THREE.Mesh; signs: THREE.Mesh; lods: THREE.BufferGeometry[]; surface: THREE.Material; touch: THREE.Mesh; hero?: HeroMaterial; site?: Construction }
interface LView { mesh: THREE.Mesh; mat: THREE.ShaderMaterial; phase: number; cells: THREE.Vector3[]; wheel: THREE.Vector3 }
export interface Job { incident: Incident; pos: THREE.Vector3; dist: number; near: boolean; /** Angle from the view direction, positive to the left. */ turn: number; /** Where to stand and what to do there. */ stand?: Post }
/** A fire within walking distance, and the water monitor that can reach it. */
export interface Fight { disaster: Disaster; post: FirePost; dist: number; /** Metres to the fire itself. */ away: number; near: boolean; turn: number }
/** A pump or burner panel beside a unit, where its feed pump is started or its furnace is lit. */
interface Station { kind: 'pump' | 'furnace'; machine: number; item: Item; at: THREE.Vector3; x: number; z: number; yaw: number }
function sprayMat() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...shared, uScale: { value: 1 }, uColor: { value: new THREE.Color('#fff') } },
    vertexShader: /* glsl */`attribute float aSeed; uniform float uTime,uScale; varying float vA; void main(){ float a=fract(uTime*(.9+aSeed*.5)+aSeed*17.), t=a*1.1; float s=(fract(aSeed*91.)-.5); vec3 v=vec3(3.2+s*1.4,1.4+fract(aSeed*37.)*1.6,(fract(aSeed*53.)-.5)*1.7); vec3 p=position+v*t+vec3(0.,-4.9*t*t,0.);
      vA=smoothstep(0.,.05,a)*(1.-a); vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; gl_PointSize=min(260.,(.16+a*1.5)*uScale/max(.6,-mv.z)); }`,
    fragmentShader: /* glsl */`uniform vec3 uColor; uniform float uDay; varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(mix(uColor,vec3(1.),.65)*mix(.35,1.,uDay),smoothstep(1.,.1,d)*vA*.75); }` });
}

function weathered(m: THREE.MeshStandardMaterial) {
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec3 vWN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz; vWN=normalize(mat3(modelMatrix)*normal);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; varying vec3 vWN;${NOISE}`).replace('#include <color_fragment>', /* glsl */`#include <color_fragment>
      vec2 sideUv=vec2(abs(vWN.x)>abs(vWN.z)?vW.z:vW.x,vW.y); vec2 wuv=abs(vWN.y)>.7?vW.xz:sideUv;
      float streak=fbm(vec2(wuv.x*2.2,wuv.y*.16)), grime=fbm(wuv*.55), speck=noise(wuv*9.);
      diffuseColor.rgb*=.80+.26*grime+.05*speck;
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.17,.09)*(.6+.6*speck),smoothstep(.60,.80,streak)*.5);
      diffuseColor.rgb*=mix(.72,1.,smoothstep(0.,1.6,vW.y));`);
  };
  return m;
}
const skyColors = /* glsl */`vec3 haze(float d){ return mix(vec3(.035,.045,.075),vec3(.70,.745,.78),d); }`;
function skyMaterial() {
  return new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { ...shared, uSun: { value: new THREE.Vector3(0, 1, 0) } },
    vertexShader: `varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: /* glsl */`uniform vec3 uSun; uniform float uDay,uTime; varying vec3 vD; ${NOISE} ${skyColors}
      void main(){ vec3 d=normalize(vD); float up=max(d.y,0.); vec3 c=mix(haze(uDay),mix(vec3(.008,.012,.035),vec3(.18,.38,.68),uDay),pow(up,.45));
        float s=max(dot(d,normalize(uSun)),0.); c+=uDay*(vec3(1.,.8,.5)*pow(s,10.)*.25+vec3(1.,.9,.7)*smoothstep(.9993,.9997,s)*4.);
        vec2 p=d.xz/(d.y+.12); float cl=smoothstep(.5,.78,fbm(p*1.1+uTime*.004))*smoothstep(.02,.25,d.y); c=mix(c,mix(vec3(.05,.055,.075),vec3(.93,.91,.88),uDay),cl*.7);
        vec2 su=vec2(atan(d.z,d.x)*90.,d.y*130.), sc=fract(su)-.5; float sh=hash(floor(su)); float st=smoothstep(.16,.0,length(sc-vec2(hash(floor(su)+7.),hash(floor(su)+3.))*.5+.25))*step(.955,sh)*(.4+.6*fract(sh*90.)); c+=st*(1.-uDay)*(1.-cl)*smoothstep(.05,.3,d.y);
        float a=atan(d.z,d.x), hill=.004+.012*fbm(vec2(a*9.,1.)); c=mix(c,haze(uDay)*vec3(.88,.92,.93),smoothstep(hill+.004,hill,d.y)*step(-.05,d.y));
        gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
}
function plumeMat() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...shared, uScale: { value: 1 } },
    vertexShader: /* glsl */`attribute float aSeed,aPower; uniform float uTime,uScale; varying float vA; void main(){ float a=fract(uTime*.07+aSeed); vec3 p=position; p.y+=a*24.; p.x+=a*a*18.+sin(aSeed*40.+a*5.)*1.6*a; p.z-=a*4.;
      vA=aPower*smoothstep(0.,.08,a)*pow(1.-a,1.5); vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; gl_PointSize=min(700.,(2.+a*14.)*uScale/max(1.,-mv.z)); }`,
    fragmentShader: /* glsl */`uniform float uDay; varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(mix(.22,.92,uDay)),smoothstep(1.,0.,d)*vA*.2); }` });
}
const dot = () => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, '#fff'); r.addColorStop(0.15, '#ffffffc0'); r.addColorStop(0.4, '#ffffff28'); r.addColorStop(1, '#fff0'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
function signTexture(text: string) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d')!; g.fillStyle = '#e9e4d6'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#f2b51d'; g.fillRect(0, 0, 512, 16); g.fillStyle = '#1d1a12'; g.textAlign = 'center'; g.textBaseline = 'middle';
  let s = 76; do g.font = `700 ${s--}px "Barlow Semi Condensed", "Arial Narrow", sans-serif`; while (g.measureText(text).width > 390); g.fillText(text, 256, 76, 400); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export class Field {
  /** Fires and explosions, drawn at full size. */
  fx = new DisasterFx({ scale: 1, surface: m => sceneryMaterial(m, 'fireengine'), open: (x, z, r) => { for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) if (!this.body.open(this.site, x + a, z + b, 0.6)) return false; return true; }, solid: (x, y, z) => this.body.blocked(this.site, x, y, z), pipe: (id, cell) => { const i = this.world?.links.findIndex(l => l.id === id) ?? -1, c = this.lviews[i]?.cells; return c ? c[Math.min(cell, c.length - 1)] : null; },
    engine: d => (this.traffic.target === d.id ? this.traffic.hose?.from ?? null : undefined),
    drones: (m, line) => { const mo = model(m.type), d = unit(m.type), s = this.world!.size(d, m.rot), c = new Construction(metres(mo.lods?.[1] ?? mo.geo), d.w * TILE, d.h * TILE, TILE, line); c.group.position.set((m.x + s.w / 2) * TILE, 0, (m.y + s.h / 2) * TILE); c.group.rotation.y = -m.rot * Math.PI / 2; return c; } });
  /** The closest fire that someone could fight. */
  fight(w: World): Fight | null {
    let best: Fight | null = null; for (const d of w.disasters) { const post = this.fx.post(w, d), s = this.fx.seat(w, d); if (!post || !s) continue; const x = post.at.x - this.body.x, z = post.at.z - this.body.z, dist = Math.hypot(x, z); if (best && best.dist <= dist) continue; const t = Math.atan2(-x, -z) - this.body.yaw; best = { disaster: d, post, dist, away: Math.hypot(s.at.x - this.body.x, s.at.z - this.body.z), near: dist < 3.4 && !this.driving && !this.jet.item && !this.body.climbing && this.body.y < 1.5, turn: Math.atan2(Math.sin(t), Math.cos(t)) }; } return best;
  }
  /** Where the monitor points while the player looks around: a little above the line of sight, because water falls. */
  sprayDir() { const b = this.body, p = Math.min(1.2, Math.max(-0.1, b.pitch) + 0.16); return new THREE.Vector3(-Math.sin(b.yaw) * Math.cos(p), Math.sin(p), -Math.cos(b.yaw) * Math.cos(p)); }
  /** The fire being hit by the plant's own firewater monitor, or by the fire engine the player drives, or 0. */
  hosing(w: World) { const j = this.jet; return j.src && j.power > 0.6 ? this.fx.reach(w, j.src.from, j.src.dir.clone().multiplyScalar(SPEED * j.power), DRAG) : 0; }
  /** Stand a short walk from a fire's monitor, looking at the fire, with your fire engine on the road close by. */
  spawnFight(w: World, d: Disaster) { this.sync(w); this.spawn(w); const p = this.fx.post(w, d); if (!p) return; const b = this.body; for (const back of [9, 6, 4, 2.2]) { b.x = p.at.x - Math.sin(p.yaw) * back + 0.6; b.z = p.at.z - Math.cos(p.yaw) * back; if (b.open(this.site, b.x, b.z, 0.6)) break; } b.settle(this.site); b.yaw = p.yaw + Math.PI; b.pitch = 0.16; const s = this.fx.seat(w, d); if (s) this.traffic.ready(this.traffic.mine[1], b, this.site, s.at, s.r, p.at.x, p.at.z); }
  scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(70, 1, 0.1, 2200); body = new Body(); third = true; xray = false; site: Site = { solids: [], units: [], ladders: [], w: W * TILE, d: HT * TILE, ground: height, limit: [-PAD * TILE + 40, -PAD * TILE + 40, (W + PAD) * TILE - 40, SHORE + 62] };
  private land = new Ground(); scenery = new Scenery(); traffic = new Traffic(); private wall = new Wall(); private jet = new Jet(); private poles = [new Pole(), new Pole()]; stations: Station[] = []; private gate = new Gate(); layout?: Layout; driving = false; private near6: THREE.Vector3[] = []; private lampClock = 0; private planned = -1;
  private sun = new THREE.DirectionalLight(0xfff0d8, 3); private hemi = new THREE.HemisphereLight(0xbfd2e6, 0x5d6040, 0.8); private sky = new THREE.Mesh(new THREE.SphereGeometry(2000, 48, 24), skyMaterial());
  private steel = weathered(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.35 })); private glass = new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: 0.14, depthWrite: false });
  private mviews: MView[] = []; private lviews: LView[] = []; private live = new THREE.Group(); private version = -1; private world?: World; private clock = 0; man = new Person('worker1', 3, ['#c98f6d', '#d8541c', '#2a1b13', '#f4f1e6']); private camDist = 4.6;
  private bulbs = [0, 1, 2, 3, 4, 5].map(() => new THREE.PointLight('#ffc27a', 0, 32, 1.6)); private flareLight = new THREE.PointLight('#ff8a35', 0, 260, 1.3); private lampAt: THREE.Vector3[] = []; private lamps = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ map: dot(), color: '#ffd08a', size: 2.6, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); private plume = new THREE.Points(new THREE.BufferGeometry(), plumeMat()); private owners: { m: Machine | null; power: number; from: number; n: number }[] = [];
  constructor(private r: THREE.WebGLRenderer) {
    this.scene.environment = skyEnvironment(r); this.scene.fog = new THREE.Fog('#bdb29e', 60, 900);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); const c = this.sun.shadow.camera; c.left = c.bottom = -55; c.right = c.top = 55; c.far = 260; this.sun.shadow.bias = -0.00015; this.sun.shadow.normalBias = 0.03;
    this.sky.renderOrder = -10; this.lamps.frustumCulled = this.plume.frustumCulled = this.sky.frustumCulled = false; this.plume.renderOrder = 5;
    this.scene.add(this.sun, this.sun.target, this.hemi, this.land.group, this.scenery.group, this.scenery.wires(), this.traffic.group, this.wall.mesh, this.jet.points, ...this.poles.map(p => p.group), this.gate.group, this.sky, this.live, this.man.root, this.lamps, this.plume, this.flareLight, ...this.bulbs, this.fx.root);
  }
  /** Stand in front of a unit, facing it. */
  spawn(w: World, near?: Machine | null, at?: { x: number; y: number }) {
    this.sync(w); const m = near ?? w.machines.find(m => m.type === 'cdu') ?? w.machines[0]; if (m) { const s = w.size(unit(m.type), m.rot); this.body.x = (m.x + s.w / 2) * TILE; this.body.z = (m.y + s.h) * TILE + 11; } else { this.body.x = (at?.x ?? 30) * TILE; this.body.z = (at?.y ?? 26) * TILE; }
    this.body.y = 0; this.body.vy = 0; this.body.climbing = null; this.body.yaw = 0; this.body.pitch = 0.12; this.getOut(); this.jet.item = null; this.body.settle(this.site); this.traffic.park(this.body, this.site, this.body.x, this.body.z);
  }
  private getOut() { this.driving = false; this.traffic.car.water = false; this.traffic.car.v = 0; if (this.man.root.parent !== this.scene) { this.traffic.empty(); this.scene.add(this.man.root); this.man.place(this.body.x, this.body.y, this.body.z, this.body.yaw); } }
  tile() { return { x: this.body.x / TILE, y: this.body.z / TILE }; }

  private sync(w: World) {
    if (w === this.world && w.version === this.version) return; const old = this.world; this.world = w; this.version = w.version;
    this.live.traverse(o => { const me = o as THREE.Mesh; if (me.isMesh && me.userData.own) me.geometry.dispose(); }); this.live.clear(); for (const v of this.mviews) v.hero?.material.dispose(); this.mviews = []; this.lviews = []; this.lampAt = []; this.owners = []; const site = this.site; site.solids = []; site.units = []; site.ladders = []; const pp: number[] = [], ps: number[] = [];
    for (const m of w.machines) {
      const mo = model(m.type), as = asset(m.type, mo), hero = mo.lods && siteMaterial(mo), lods = mo.lods ?? [mo.geo], s = w.size(unit(m.type), m.rot), group = new THREE.Group(), body = new THREE.Mesh(lods[0], hero?.material ?? this.steel), cx = (m.x + s.w / 2) * TILE, cz = (m.y + s.h / 2) * TILE, a = -m.rot * Math.PI / 2, co = Math.round(Math.cos(a)), si = Math.round(Math.sin(a)), at = (x: number, z: number) => [cx + x * co + z * si, cz - x * si + z * co], place = (q: { x: number; y: number; z: number } | null) => { if (!q) return null; const [x, z] = at(q.x, q.z); return { x, y: q.y, z }; };
      group.position.set(cx, 0, cz); group.rotation.y = a; group.updateMatrixWorld(true); body.castShadow = body.receiveShadow = true; body.scale.setScalar(TILE); group.add(body); const touch = new THREE.Mesh(lods.at(-1)!, this.dark); touch.scale.setScalar(TILE); touch.visible = false; touch.userData.pick = m; group.add(touch); const box = lods[0].boundingBox!; this.live.add(group);
      if (m.built >= 1) {
        site.units.push({ shape: as.shape, x: cx, z: cz, co, si, r: Math.max(-box.min.x, box.max.x, -box.min.z, box.max.z) * TILE + 1 });
        for (const q of as.ladders) { const [x, z] = at(q.x, q.z); site.ladders.push({ ...q, x, z, nx: q.nx * co + q.nz * si, nz: -q.nx * si + q.nz * co, up: place(q.up), down: place(q.down) }); }
      } else site.solids.push({ x: cx, z: cz, hw: s.w * TILE / 2, hd: s.h * TILE / 2, y0: 0, y1: 3 });
      const cores = mo.cores.map(c => { const me = new THREE.Mesh(new THREE.CylinderGeometry(c.r * TILE, c.r * TILE, c.h * TILE, 28), coreMaterial(c.hot, c.cool)); me.userData.own = true; me.position.set(c.x * TILE, c.y * TILE, c.z * TILE); if (c.lying) me.rotation.z = Math.PI / 2; me.visible = false; group.add(me); return me; });
      const beacon = new THREE.MeshBasicMaterial({ color: LEVEL.idle }), name = m.type === 'dock' ? 'Sales dock' : unit(m.type).name, tex = new THREE.MeshStandardMaterial({ map: signTexture(name), roughness: 0.6 }), signs = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.8, 0.06), [this.dark, this.dark, this.dark, this.dark, tex, tex]);
      const sx = m.x * TILE + 2.2, sz = (m.y + s.h) * TILE + 0.4; signs.position.set(sx, 2.1, sz); signs.castShadow = true; signs.userData.own = true; const posts = new THREE.Mesh(this.postGeo, this.dark), bulb = new THREE.Mesh(this.bulbGeo, beacon); posts.position.set(sx, 0, sz); posts.castShadow = true; bulb.position.set(sx + 1.75, 2.75, sz); this.live.add(signs, posts, bulb); site.solids.push({ x: sx, z: sz, hw: 1.6, hd: 0.06, y0: 0, y1: 2.5 });
      const v: MView = { group, body, cores, beacon, signs, lods, hero, touch, surface: body.material as THREE.Material };
      if (m.built < 1) { const mat = (hero ?? { material: weathered(new THREE.MeshStandardMaterial({ vertexColors: true })) }).material, d = unit(m.type); v.site = new Construction(metres(lods[1] ?? lods[0]), d.w * TILE, d.h * TILE, TILE, printable(mat, TILE)); body.material = mat; group.add(v.site.group); }
      if (m.type === 'tank') { v.roof = new THREE.Mesh(this.roofGeo, new THREE.MeshStandardMaterial({ roughness: 0.5, metalness: 0.2 })); v.roof.receiveShadow = true; group.add(v.roof); }
      if (mo.flare) { v.flame = new THREE.Mesh(new THREE.PlaneGeometry(14, 22).translate(0, 11, 0), flameMaterial()); v.glow = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), glowMaterial('#ff7a26')); (v.glow.material as THREE.ShaderMaterial).depthTest = true; const [x, z] = at(mo.flare[0] * TILE, mo.flare[2] * TILE); v.flame.position.set(x, mo.flare[1] * TILE, z); v.glow.position.set(x, mo.flare[1] * TILE + 5, z); v.flame.userData.own = v.glow.userData.own = true; this.live.add(v.flame, v.glow); }
      for (const l of mo.lamps) this.lampAt.push(new THREE.Vector3(...l).multiplyScalar(TILE).applyMatrix4(group.matrixWorld)); const from = ps.length; for (const q of mo.stacks) for (let i = 0; i < 22; i++) { const p = new THREE.Vector3(...q).multiplyScalar(TILE).applyMatrix4(group.matrixWorld); pp.push(p.x, p.y, p.z); ps.push(i / 22 + Math.random() * 0.04); } if (ps.length > from) this.owners.push({ m, power: 1.4, from, n: ps.length - from }); this.mviews.push(v);
    }
    this.racks(w); if (!this.layout || this.planned !== w.version || old !== w) { this.layout = plan(w, old === w ? this.layout : undefined); this.planned = w.version; } this.land.lay(this.layout); this.stands.clear(); this.stations = this.place(w); const near = (i: Item) => this.stations.some(q => Math.hypot(q.item.x - i.x, q.item.z - i.z) < 3 || Math.hypot(q.x - i.x, q.z - i.z) < 2.2); this.scenery.lay({ ...this.layout, items: [...this.layout.items.filter(i => !near(i)), ...this.stations.map(q => q.item)] }, site); this.traffic.lay(this.layout, this.body, site, this.posts()); this.wall.lay(this.layout); this.gate.lay(this.layout); this.lampAt.push(...this.scenery.lamps); this.lampClock = 0; if (this.jet.item && !this.layout.items.includes(this.jet.item)) this.jet.item = null;
    for (const q of this.scenery.stacks) { const from = ps.length; for (let i = 0; i < 14; i++) { pp.push(q.at.x, q.at.y, q.at.z); ps.push(i / 14 + Math.random() * 0.06); } this.owners.push({ m: null, power: q.power, from, n: 14 }); }
    const lg = new THREE.BufferGeometry().setFromPoints(this.lampAt); this.lamps.geometry.dispose(); this.lamps.geometry = lg; const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); pg.setAttribute('aSeed', new THREE.Float32BufferAttribute(ps, 1)); pg.setAttribute('aPower', new THREE.Float32BufferAttribute(ps.map(() => 0), 1)); this.plume.geometry.dispose(); this.plume.geometry = pg;
  }
  private dark = new THREE.MeshStandardMaterial({ color: '#4c4b48', roughness: 0.6, metalness: 0.4 }); private bulbGeo = new THREE.SphereGeometry(0.16, 14, 10); private roofGeo = tankRoof().scale(TILE, TILE, TILE); private postGeo = mergeGeometries([-1.4, 1.4].map(x => new THREE.BoxGeometry(0.09, 2.6, 0.09).translate(x, 1.3, 0)))!;

  /** Pumps and burner panels stand just inside the edge of their unit, wherever there is room for them and for a person in front. */
  private place(w: World): Station[] {
    const out: Station[] = [], b = this.body; for (const m of w.machines) if (m.built >= 1) for (const kind of ['furnace', 'pump'] as const) {
      if (!(kind === 'furnace' ? FIRED : PUMPED).includes(m.type)) continue; const s = w.size(unit(m.type), m.rot), [hw, hd, bx, bz, by, sz] = kind === 'pump' ? [1.65, 0.85, -1, 0.68, 1.36, 1.24] : [1.05, 0.7, -0.25, 0.14, 1.28, 0.74]; let hit: Station | null = null;
      for (const inset of [-1.05, 1.35]) for (const [ox, oz] of [[0, 1], [1, 0], [-1, 0], [0, -1]]) { const len = (ox ? s.h : s.w) * TILE, t = Math.atan2(ox, oz), c = Math.round(Math.cos(t)), k = Math.round(Math.sin(t)); for (let u = hw + 0.4; u < len - hw && !hit; u += 0.8) {
        const X = m.x * TILE + (ox ? (ox > 0 ? s.w * TILE + inset : -inset) : u), Z = m.y * TILE + (oz ? (oz > 0 ? s.h * TILE + inset : -inset) : u), to = (x: number, z: number): [number, number] => [X + x * c + z * k, Z - x * k + z * c], tx = Math.floor(X / TILE), ty = Math.floor(Z / TILE); if (out.some(q => Math.hypot(q.item.x - X, q.item.z - Z) < 4.5) || (Math.abs(X - m.x * TILE - 2.2) < hw + 2 && Math.abs(Z - (m.y + w.size(unit(m.type), m.rot).h) * TILE - 0.4) < 3.5) || // Not behind the sign.
           (inset > 0 && inside(tx, ty) && this.layout!.roads[tileAt(tx, ty)])) continue;
        let ok = b.open(this.site, ...to(bx, sz)); for (let i = -hw; ok && i <= hw + 0.01; i += hw / 2) for (const q of [-hd, 0, hd]) if (!b.open(this.site, ...to(i, q))) { ok = false; break; } if (!ok) continue; const [ax, az] = to(bx, bz), [px, pz] = to(bx, sz); hit = { kind, machine: m.id, item: { name: kind === 'pump' ? 'pumpset' : 'burnerpanel', x: X, z: Z, turn: t }, at: new THREE.Vector3(ax, by, az), x: px, z: pz, yaw: t };
      } } if (hit) out.push(hit);
    } return out;
  }
  /** Places where the crew spends part of the day: checking a panel, or talking outside the control room. */
  private posts(): Post[] {
    const o: Post[] = [], c = this.layout!.items.find(i => i.name === 'control') ?? this.layout!.items.find(i => i.name === 'office'); if (c) { const co = Math.cos(c.turn), si = Math.sin(c.turn), to = (x: number, z: number) => ({ x: c.x + x * co + z * si, z: c.z - x * si + z * co }), a = to(-3, 7.2), b = to(-1.75, 7.5), h = new THREE.Vector3(0, 1.62, 0); if (this.body.open(this.site, a.x, a.z) && this.body.open(this.site, b.x, b.z)) { const y = Math.atan2(-(b.x - a.x), -(b.z - a.z)); o.push({ ...a, yaw: y, clip: 'talk', at: h.clone().add(new THREE.Vector3(b.x, 0, b.z)) }, { ...b, yaw: y + Math.PI, clip: 'talk', at: h.clone().add(new THREE.Vector3(a.x, 0, a.z)) }); } }
    // Beside the panel, so there is always room to work at it.
    this.stations.forEach((q, i) => { if (i % 3) return; for (const s of [1.5, -1.5]) { const x = q.x + Math.cos(q.yaw) * s + Math.sin(q.yaw) * 0.4, z = q.z - Math.sin(q.yaw) * s + Math.cos(q.yaw) * 0.4; if (this.body.open(this.site, x, z)) { o.push({ x, z, yaw: Math.atan2(-(q.at.x - x), -(q.at.z - z)), clip: 'inspect', at: q.at }); return; } } }); return o;
  }
  private stands = new Map<string, Post[]>();
  /** Where people stand for a job: the first does the work, the second helps or watches. */
  private stand(i: { id: number; kind: string; machine?: number }, p: THREE.Vector3, r = 0): Post[] {
    const key = i.id + i.kind, old = this.stands.get(key); if (old) return old; const b = this.body, o: Post[] = [], look = (x: number, z: number) => Math.atan2(-(p.x - x), -(p.z - z)), ring = (r: number, clip: Clip, min = 0) => { for (let k = 0; k < 16; k++) { const a = Math.PI / 2 + (k % 2 ? -1 : 1) * Math.ceil(k / 2) * (Math.PI / 8), x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r; if (b.open(this.site, x, z) && o.every(q => Math.hypot(q.x - x, q.z - z) > min)) { o.push({ x, z, yaw: look(x, z), clip, at: p.clone() }); return; } } };
    const q = this.stations.find(q => q.machine === i.machine && q.kind === i.kind); if (q) { o.push({ x: q.x, z: q.z, yaw: q.yaw, clip: 'panel', at: q.at }); ring(2.2, 'inspect', 1); } else if (i.kind === 'valve') { for (const r of [0.66, 0.75, 0.9]) if (!o.length) ring(r, 'valve'); ring(1.9, 'inspect', 1.1); } else if (i.kind === 'leak') { for (const r of [1.5, 1.9, 1.2, 2.6]) if (!o.length) ring(r, 'clamp'); ring(3.4, 'point', 1.6); } else if (i.kind === 'fire') { ring(r + 14, 'point'); ring(r + 16, 'talk', 3); } else ring(1.2, 'panel');
    this.stands.set(key, o); return o;
  }

  /** Every blueprint pipe becomes a line on an overhead rack: steel frames, cross beams, utility lines, and drops with valves. */
  private racks(w: World) {
    const frames: THREE.BufferGeometry[] = [], tiles = new Map<string, Set<string>>(), color = (g: THREE.BufferGeometry, c: string) => { const q = g.index ? g.toNonIndexed() : g, k = new THREE.Color(c), n = q.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) k.toArray(a, i * 3); q.setAttribute('color', new THREE.BufferAttribute(a, 3)); return q; };
    const box = (sx: number, sy: number, sz: number, x: number, y: number, z: number, c = '#6f7a72') => frames.push(color(new THREE.BoxGeometry(sx, sy, sz).translate(x, y, z), c));
    const slots = new Map<string, number>();
    for (const l of w.links) {
      const ka = `${l.a}o${l.ap}`, kb = `${l.b}i${l.bp}`, slot = Math.max(slots.get(ka) ?? 0, slots.get(kb) ?? 0), off = (slot % 4) * 0.62; slots.set(ka, slot + 1); slots.set(kb, slot + 1);
      const a = w.portsAt(w.byId(l.a)).find(p => p.out && p.index === l.ap)!, b = w.portsAt(w.byId(l.b)).find(p => !p.out && p.index === l.bp)!, d0 = D[a.dir], d1 = D[(b.dir + 2) % 4], c = l.path.map(p => [(p.x + 0.5) * TILE, (p.y + 0.5) * TILE]);
      const pts: THREE.Vector3[] = [], push = (x: number, y: number, z: number) => { const v = new THREE.Vector3(x + off, y, z + off); if (!pts.length || pts.at(-1)!.distanceTo(v) > 1e-3) pts.push(v); }, lev = (dx: number) => (dx !== 0 ? LOW : HIGH), end = c.at(-1)!;
      const raw = (e: number[], d: number[], k: number, y: number) => pts.push(new THREE.Vector3(e[0] + d[0] * k, y, e[1] + d[1] * k)), n1 = [-d1[0], -d1[1]], n0 = [-d0[0], -d0[1]];
      raw(c[0], n0, TILE / 2, PORT_Y);
      if (c.length < 2) { /* straight across */ }
      else {
        let dx = Math.sign(c[1][0] - c[0][0]); raw(c[0], n0, 3, PORT_Y); push(c[0][0] + n0[0] * 3, REACH, c[0][1] + n0[1] * 3); push(c[0][0], REACH, c[0][1]); push(c[0][0], lev(dx), c[0][1]);
        c.forEach((p, i) => { const nd = i < c.length - 1 ? Math.sign(c[i + 1][0] - p[0]) : dx; if ((nd !== 0) !== (dx !== 0)) { push(p[0], lev(dx), p[1]); push(p[0], lev(nd), p[1]); } dx = nd; const ax = nd !== 0 ? 'x' : 'z', k = `${l.path[i].x},${l.path[i].y}`; (tiles.get(k) ?? tiles.set(k, new Set()).get(k)!).add(ax); });
        push(end[0], lev(dx), end[1]); push(end[0], REACH, end[1]); push(end[0] + d1[0] * 3, REACH, end[1] + d1[1] * 3); raw(end, d1, 3, PORT_Y);
      }
      raw(end, d1, TILE / 2, PORT_Y);
      const gs: THREE.BufferGeometry[] = []; let dist = 0; const tag = (g: THREE.BufferGeometry, f: (y: number) => number) => { const n = g.attributes.position.count, q = new Float32Array(n); for (let i = 0; i < n; i++) q[i] = f(g.attributes.position.getY(i)) / 4; g.setAttribute('aDist', new THREE.BufferAttribute(q, 1)); g.deleteAttribute('uv'); return g; }, UP = new THREE.Vector3(0, 1, 0);
      for (let i = 1; i < pts.length; i++) {
        const p = pts[i - 1], q = pts[i], len = p.distanceTo(q), dir = q.clone().sub(p).normalize(), rot = new THREE.Quaternion().setFromUnitVectors(UP, dir), mid = p.clone().add(q).multiplyScalar(0.5), base = dist;
        gs.push(tag(new THREE.CylinderGeometry(PR, PR, len, 18), y => base + y + len / 2).applyMatrix4(new THREE.Matrix4().compose(mid, rot, new THREE.Vector3(1, 1, 1)))); dist += len;
        if (i < pts.length - 1) { const at = dist; gs.push(tag(new THREE.SphereGeometry(PR * 1.05, 16, 12), () => at).translate(q.x, q.y, q.z)); }
        for (let k = 1.4; k < len - 0.4; k += 6) { const f = tag(new THREE.CylinderGeometry(PR * 1.45, PR * 1.45, 0.12, 18), () => base + k); gs.push(f.applyMatrix4(new THREE.Matrix4().compose(p.clone().addScaledVector(dir, k), rot, new THREE.Vector3(1, 1, 1)))); }
      }
      // The models end in a wide coupling. A reducer brings it down to the size of the line.
      for (const [e, d, s0] of [[c[0], n0, 0], [end, d1, dist]] as const) { const rot = new THREE.Quaternion().setFromUnitVectors(UP, new THREE.Vector3(-d[0], 0, -d[1])); for (const [r0, r1, h, at] of [[1.05, 1.05, 0.12, 0.06], [1.42, 1.42, 0.22, 0.2], [1.0, PR, 0.6, 0.6]]) gs.push(tag(new THREE.CylinderGeometry(r1, r0, h, 28), () => s0).applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(e[0] + d[0] * (TILE / 2 - at), PORT_Y, e[1] + d[1] * (TILE / 2 - at)), rot, new THREE.Vector3(1, 1, 1)))); }
      const mat = pipeMaterial(), mesh = new THREE.Mesh(mergeGeometries(gs)!, mat); mesh.castShadow = true; mesh.userData = { pick: l, own: true }; this.live.add(mesh);
      const dxs = l.path.map((p, i) => (i < l.path.length - 1 ? l.path[i + 1].x - p.x : i ? p.x - l.path[i - 1].x : 1)); this.lviews.push({ mesh, mat, phase: 0, wheel: new THREE.Vector3(end[0] + off + d1[0] * 1.5, WHEEL, end[1] + off + d1[1] * 1.5), cells: c.map((p, i) => new THREE.Vector3(p[0] + off, c.length < 2 ? PORT_Y : dxs[i] !== 0 ? LOW : HIGH, p[1] + off)) });
      // Block valve with a red handwheel at each end, and a plinth under the elbow.
      if (c.length > 1) for (const [e, d] of [[c[0], [-d0[0], -d0[1]]], [end, d1]] as const) {
        const x = e[0] + off + d[0] * 1.5, z = e[1] + off + d[1] * 1.5, turned = d[0] === 0; box(0.75, 0.62, 0.75, x, REACH, z, '#3f5f7d'); for (const s of [-0.4, 0.4]) box(turned ? 0.8 : 0.08, 0.8, turned ? 0.08 : 0.8, x + (turned ? 0 : s), REACH, z + (turned ? s : 0), '#8b8d8c');
        const ring = [new THREE.CylinderGeometry(0.04, 0.04, 0.45, 8).translate(x, WHEEL - 0.2, z), new THREE.TorusGeometry(0.3, 0.035, 8, 24).rotateX(Math.PI / 2).translate(x, WHEEL, z), new THREE.BoxGeometry(0.6, 0.04, 0.05).translate(x, WHEEL, z), new THREE.BoxGeometry(0.05, 0.04, 0.6).translate(x, WHEEL, z)]; ring.forEach((g, i) => frames.push(color(g, i ? '#b32a1c' : '#b9b6ad')));
        for (const k of [0.1, 2.7]) box(0.45, REACH - PR, 0.45, e[0] + off + d[0] * k, (REACH - PR) / 2, e[1] + off + d[1] * k, '#8d8a82'); this.site.solids.push({ x, z, hw: turned ? 0.35 : 1.75, hd: turned ? 1.75 : 0.35, y0: 0, y1: 1.75 });
      }
    }
    for (const [k, axes] of tiles) {
      const [tx, ty] = k.split(',').map(Number), x = (tx + 0.5) * TILE, z = (ty + 0.5) * TILE;
      for (const ax of axes) {
        const along = ax === 'x', y = (along ? LOW : HIGH) - PR - 0.14, hw = 2.35, P = (u: number, v: number): [number, number] => (along ? [x + u, z + v] : [x + v, z + u]), b = (len: number, h: number, wide: number, u: number, yy: number, v: number, c?: string) => { const [px, pz] = P(u, v); box(along ? len : wide, h, along ? wide : len, px, yy, pz, c); };
        const at = 3.2; for (const s of [-1, 1]) { b(0.26, y, 0.07, at, y / 2, s * hw - 0.1); b(0.26, y, 0.07, at, y / 2, s * hw + 0.1); b(0.05, y, 0.2, at, y / 2, s * hw); b(0.7, 0.3, 0.7, at, 0.15, s * hw, '#8d8a82'); b(TILE, 0.2, 0.12, 0, y - 0.35, s * hw); const [px, pz] = P(at, s * hw); this.site.solids.push({ x: px, z: pz, hw: 0.15, hd: 0.15, y0: 0, y1: y }); }
        b(0.2, 0.28, hw * 2 + 0.3, at, y, 0);
        for (const [v, r, c] of [[-1.15, 0.09, '#c9c6bd'], [-1.5, 0.06, '#5e8f6a'], [-1.75, 0.06, '#c9c6bd']] as const) { const g = new THREE.CylinderGeometry(r, r, TILE, 8), [px, pz] = P(0, v); if (along) g.rotateZ(Math.PI / 2); else g.rotateX(Math.PI / 2); frames.push(color(g.translate(px, y + 0.14 + r, pz), c)); }
      }
    }
    if (frames.length) { const me = new THREE.Mesh(mergeGeometries(frames.map(g => { g.deleteAttribute('uv'); return g; }))!, this.steel); me.castShadow = me.receiveShadow = true; me.userData.own = true; this.live.add(me); }
  }
  /** Pipes that glow, and the unit under the marker, during a tour. */
  lit = new Set<number>(); private marker = new THREE.Mesh(new THREE.OctahedronGeometry(1.6).scale(1, 1.5, 1), new THREE.MeshBasicMaterial({ color: '#ffd23f', fog: false }));
  /** Distance and direction to a unit, and a marker above it. */
  guide(w: World, m: Machine | null) {
    this.marker.visible = !!m; if (!m) return null; if (!this.marker.parent) this.scene.add(this.marker); const s = w.size(unit(m.type), m.rot), x = (m.x + s.w / 2) * TILE, z = (m.y + s.h / 2) * TILE, b = this.body, ex = Math.max(0, Math.abs(b.x - x) - s.w * TILE / 2), ez = Math.max(0, Math.abs(b.z - z) - s.h * TILE / 2);
    this.marker.position.set(x, model(m.type).top * TILE + 5 + Math.sin(this.clock * 2) * 0.6, z); this.marker.rotation.y = this.clock; const t = Math.atan2(-(x - b.x), -(z - b.z)) - b.yaw; return { dist: Math.hypot(ex, ez), turn: Math.atan2(Math.sin(t), Math.cos(t)) };
  }
  building = 0; private q: Quality = QUALITY.high; private spray: THREE.Points[] = []; private wheel = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.05, 10, 32), new THREE.MeshBasicMaterial({ color: '#ffd23f' })); private spokes = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.07, 0.07), this.wheel.material);
  quality(q: Quality) {
    this.q = q; this.sun.castShadow = q.shadow > 0; if (q.shadow) { this.sun.shadow.map?.dispose(); this.sun.shadow.map = null; this.sun.shadow.mapSize.setScalar(q.shadow); } this.bulbs.forEach((b, i) => (b.visible = i < q.lights)); this.plume.visible = q.steam; this.fx.quality(q); (this.scene.fog as THREE.Fog).far = q.haze; this.land.quality(q.detail > 200 ? 22000 : q.detail > 60 ? 8000 : 0); this.scenery.refresh();
  }
  private jobPos(w: World, i: Incident) {
    if (i.machine) { const q = this.stations.find(q => q.machine === i.machine && q.kind === i.kind); if (q) return q.at; const m = w.byId(i.machine), s = m && w.size(unit(m.type), m.rot); return m ? new THREE.Vector3(m.x * TILE + 2.2, 1.4, (m.y + s.h) * TILE + 0.4) : null; }
    const v = this.lviews[w.links.findIndex(l => l.id === i.link)]; return !v ? null : i.kind === 'valve' ? v.wheel : v.cells[Math.min(i.cell, v.cells.length - 1)];
  }
  /** The closest thing that needs hands on it. */
  job(w: World): Job | null {
    let best: Job | null = null; for (const i of w.incidents) { const pos = this.jobPos(w, i); if (!pos) continue; const x = pos.x - this.body.x, z = pos.z - this.body.z, dist = Math.hypot(x, z); if (best && best.dist <= dist) continue; let turn = Math.atan2(-x, -z) - this.body.yaw; turn = Math.atan2(Math.sin(turn), Math.cos(turn)); best = { incident: i, pos, dist, near: dist < (i.kind === 'leak' ? 3.6 : 2.4) && !this.body.climbing && !this.driving && this.body.y < 3, turn }; } if (best?.near) { const s = this.stand(best.incident, best.pos).filter(q => q.clip !== 'inspect' && q.clip !== 'point'); best.stand = s[0]; } return best;
  }
  /** Turn of the valve wheel while someone works on it, 0 to 1. */
  effort = 0;
  private jobs(w: World) {
    let n = 0; const valve = w.incidents.find(i => i.kind === 'valve'), at = valve && this.jobPos(w, valve); this.wheel.visible = !!at; if (at) { if (!this.wheel.parent) { this.wheel.add(this.spokes); this.scene.add(this.wheel); } this.wheel.position.copy(at); this.wheel.rotation.set(-Math.PI / 2, 0, 0); this.wheel.rotation.z = this.effort * Math.PI * 4 + (valve.crew && this.traffic.at(valve.id).length ? this.clock * 1.6 : 0); const near = this.job(w)?.near; this.wheel.scale.setScalar(near ? 1.05 : 1.05 + 0.12 * Math.sin(this.clock * 6)); }
    for (const i of w.incidents) if (i.kind === 'leak') { const p = this.jobPos(w, i); if (!p) continue; let s = this.spray[n++]; if (!s) { const g = new THREE.BufferGeometry(), N = 220; g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute('aSeed', new THREE.Float32BufferAttribute(Array.from({ length: N }, (_, k) => (k + 0.5) / N), 1)); s = new THREE.Points(g, sprayMat()); s.frustumCulled = false; s.renderOrder = 6; this.spray.push(s); this.scene.add(s); } s.visible = true; s.position.copy(p); const u = (s.material as THREE.ShaderMaterial).uniforms; u.uScale.value = (this.plume.material as THREE.ShaderMaterial).uniforms.uScale.value; u.uColor.value.set(describe(w.links.find(l => l.id === i.link)!.sample).color); }
    for (; n < this.spray.length; n++) this.spray[n].visible = false;
  }
  /** Everything a crew could be sent to. */
  private calls(w: World): Call[] {
    return [...w.incidents.flatMap(i => { const pos = this.jobPos(w, i); return pos ? [{ id: i.id, crew: i.crew, pos, stand: i.crew ? this.stand(i, pos) : [] }] : []; }),
      ...w.disasters.flatMap(d => { const s = this.fx.seat(w, d); return s ? [{ id: d.id, crew: d.crew, pos: s.at, stand: d.crew ? this.stand({ id: d.id, kind: 'fire' }, s.at, s.r) : [], fire: { r: s.r, here: w.day >= d.crew } }] : []; })];
  }
  /** Poles in the hands of whoever is clamping a leak. */
  private clamps(w: World) {
    const t = this.traffic, leaks = w.incidents.filter(i => i.kind === 'leak'), mine = this.effort > 0.02 && this.task?.clip === 'clamp' ? this.task : null; this.poles[0].set(mine ? this.man.where('gripR') : null, mine?.at ?? this.sky.position, this.effort); const other = leaks.map(i => ({ i, c: t.at(i.id).find(c => c.post!.clip === 'clamp') })).find(q => q.c); this.poles[1].set(other ? other.c!.p.where('gripR') : null, other ? this.jobPos(w, other.i)! : this.sky.position, other ? 1 - (other.i.crew - w.day) / CREW_DAYS : 0);
  }
  /** Stand a short walk from a job, so there is still something to find. */
  spawnNear(w: World, i: Incident) {
    this.spawn(w); const p = this.jobPos(w, i); if (!p) return; const b = this.body;
    const q = this.stations.find(q => q.at === p), d = q ? [Math.sin(q.yaw), Math.cos(q.yaw)] : [0.19, 0.98]; b.x = p.x + d[0] * 20; b.z = p.z + d[1] * 20; b.yaw = Math.atan2(d[0], d[1]); b.pitch = 0.04; b.settle(this.site);
  }
  /** Something within reach that E can use. */
  usable(): { kind: 'leave' | 'release' | 'car' | 'monitor' | 'console'; text: string; item?: Item } | null {
    const b = this.body; if (this.driving) return { kind: 'leave', text: 'E gets out' }; if (this.jet.item) return { kind: 'release', text: 'Look around to aim the water. E lets go' }; if (b.climbing) return null; const c = b.y < 1 ? this.traffic.near(b.x, b.z) : null; if (c) return { kind: 'car', text: `E drives the ${c.spec.name}` };
    if (this.wall.item) { const p = this.wall.to(0, -1), q = this.wall.to(1, -1); if (Math.abs((b.x - p.x) * (q.x - p.x) + (b.z - p.z) * (q.z - p.z)) < 8.5 && Math.abs((b.x - p.x) * -(q.z - p.z) + (b.z - p.z) * (q.x - p.x)) < 1.6 && b.y < 1) return { kind: 'console', text: 'E opens the blueprint at the operator desk' }; }
    const m = b.y < 1 && this.layout?.items.find(i => i.name === 'monitor' && Math.hypot(i.x - b.x, i.z - b.z) < 2); return m ? { kind: 'monitor', text: 'E opens the firewater monitor', item: m } : null;
  }
  /** Use what is in reach. Says what happened, so the caller can open the blueprint. */
  use() {
    const u = this.usable(), b = this.body, t = this.traffic; if (!u) return null;
    if (u.kind === 'car') { t.car = t.near(b.x, b.z)!; this.driving = true; b.yaw = t.car.yaw; b.pitch = -0.12; } else if (u.kind === 'leave') { const c = t.car, side = c.spec.wide / 2 + 0.7, f = c.spec.hip[0]; b.x = c.x - Math.cos(c.yaw) * side - Math.sin(c.yaw) * f; b.z = c.z + Math.sin(c.yaw) * side - Math.cos(c.yaw) * f; b.y = 0; b.settle(this.site); this.getOut(); }
    else if (u.kind === 'monitor') this.jet.item = u.item!; else if (u.kind === 'release') this.jet.item = null; return u.kind;
  }
  /** Name and purpose of the scenery straight ahead. */
  look(): [string, string] | null { const who = this.driving ? null : this.traffic.facing(this.body.x, this.body.z, this.body.yaw); if (who) return [who.role, this.says(who.mode)]; const d = this.cam.getWorldDirection(new THREE.Vector3()), p = this.cam.position, n = this.body.seen(this.site, p.x + d.x * (this.third ? this.camDist : 0), p.y + d.y * (this.third ? this.camDist : 0), p.z + d.z * (this.third ? this.camDist : 0), d.x, d.y, d.z); return n ? ABOUT[n] ?? null : null; }
  /** What the crew has to say. It is always something true about the plant right now. */
  private says(mode: string) { const w = this.world!, i = w.incidents[0], d = w.disasters[0]; if (d) return `${describeDisaster(w, d)}! ${d.crew ? 'The fire crew is on it.' : 'Get water on it, and keep your distance.'}`; if (mode === 'go') return 'On the way to a job. Keep clear.'; if (mode === 'work') return 'Nearly done here.'; if (i) return `${w.describeIncident(i)}. ${i.crew ? 'A crew is on it.' : 'Somebody should see to that.'}`; const bad = w.machines.find(m => m.level === 'bad') ?? w.machines.find(m => m.level === 'warn'); return bad ? `Have a look at the ${unit(bad.type).name}. ${bad.text}` : 'All quiet. Everything is running well.'; }
  /** Water running nearby, for the sound. */
  get spraying() { return Math.max(this.jet.power, this.traffic.hose ? 0.4 : 0); }
  /** Forks up or down: 1, 0, or -1. */ lever = 0; private task?: Post; private shoulder = { x: 0.55, y: 0.25, goal: 0.55 };
  /** How far back the camera can go before something is in the way. */
  private room(o: THREE.Vector3, dir: THREE.Vector3, far: number) { const b = this.body, s = this.site; let d = 0; if (b.blocked(s, o.x, o.y, o.z)) return 0; while (d < far && !b.blocked(s, o.x - dir.x * (d + 0.3), o.y - dir.y * (d + 0.3), o.z - dir.z * (d + 0.3))) d += 0.1; return d; } private face = 0; private pace = 0; private airborne = 0; private rise = 0; private feet = [0, 0]; private call = 0;
  /** What the player is looking at, within reach of a shout. */
  aim(): Machine | Link | null {
    const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(0, 0), this.cam); r.near = this.third ? this.camDist + 0.3 : 0.1; r.far = 70; const hit = r.intersectObjects([...this.mviews.map(v => v.touch), ...this.lviews.map(v => v.mesh)], false)[0]; return hit ? hit.object.userData.pick : null;
  }
  /** The player's own body. In first person you see your arms, legs, and shadow. */
  private animate(dt: number, dir: THREE.Vector3, ox: number, oz: number) {
    const b = this.body, m = this.man, dx = b.x - ox, dz = b.z - oz, v = dt > 0 ? Math.hypot(dx, dz) / dt : 0; this.pace += (Math.min(12, v) - this.pace) * Math.min(1, dt * 14); this.airborne = b.onGround || b.climbing ? 0 : this.airborne + dt; let goal = this.face, back = false; const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
    if (this.task) goal = this.task.yaw; else if (b.climbing) goal = Math.atan2(-b.climbing.nx, -b.climbing.nz); else if (v > 0.4) { const h = Math.atan2(-dx, -dz), r = wrap(h - b.yaw); back = Math.abs(r) > 1.9; goal = back ? h + Math.PI : h; } else if (this.jet.item) goal = b.yaw; else if (Math.abs(wrap(b.yaw - this.face)) > (this.third ? 1.1 : 0.5)) goal = b.yaw; this.face += wrap(goal - this.face) * Math.min(1, dt * (b.climbing ? 20 : 10));
    const c = Math.cos(this.face), s = Math.sin(this.face), set = this.third ? 0 : 0.13, x = b.x + s * set, z = b.z + c * set; m.rig.show(0); m.root.visible = true; m.place(x, b.climbing ? b.y : this.rise, z, this.face); m.rig.by.head.scale.setScalar(this.third ? 1 : 0.001); if (this.third && this.camDist < 0.9) m.rig.show(-1);
    const floor = (lx: number, lz: number) => { const k = lx < 0 ? 0 : 1, y = b.floor(this.site, b.y, x + lx * c + lz * s, z - lx * s + lz * c) - this.rise, f = Math.abs(y) < 0.5 ? y : 0; return (this.feet[k] += (f - this.feet[k]) * 0.3); };
    const clip: Clip = this.task ? this.task.clip : b.climbing ? 'climb' : this.airborne > 0.14 ? 'fall' : this.jet.item ? 'monitor' : 'gait', ahead = this.cam.position.clone().addScaledVector(dir, 30);
    m.step(dt, clip, { v: this.pace * (back ? -1 : 1), climb: b.climbing ? b.y - b.climbing.y0 : 0, at: this.task?.at ?? (this.jet.item ? new THREE.Vector3(x - s * 0.52, 1.18, z - c * 0.52) : undefined), done: this.effort, look: this.third && !this.task && !b.climbing ? ahead : null, turn: b.pitch, floor: b.onGround && !b.climbing ? floor : undefined });
  }
  frame(w: World, dt: number, speed: number, inp: Input, sel: Machine | Link | null) {
    this.sync(w); this.clock += dt; shared.uTime.value = this.clock; const b = this.body; this.site.movers = this.traffic.movers; if (this.jet.item && (inp.fwd || inp.side)) this.jet.item = null;
    const car = this.traffic.car, ox = b.x, oz = b.z; let turned = 0; if (this.driving) { for (let left = dt; left > 0; left -= 0.02) turned += car.drive(b, this.site, inp.fwd, inp.side, inp.jump || inp.run, Math.min(left, 0.02)); b.yaw += car.kind === 'fireengine' && car.water ? 0 : turned; b.x = car.x; b.z = car.z; b.y = 0.35; b.speed = 0; car.height = Math.max(0, Math.min(LIFT, car.height + this.lever * dt * 0.55)); }
    else for (let left = dt; left > 0; left -= 0.02) b.move(this.site, { ...inp, jump: inp.jump && left === dt }, Math.min(left, 0.02));
    this.task = undefined; if (this.effort > 0.02 && !this.driving) { const j = this.job(w); if (j?.stand) { this.task = j.stand; const k = Math.min(1, dt * 7); b.x += (j.stand.x - b.x) * k; b.z += (j.stand.z - b.z) * k; } }
    const day = THREE.MathUtils.smoothstep(w.hour, 5, 8) * (1 - THREE.MathUtils.smoothstep(w.hour, 18, 21)), a = ((w.hour - 6) / 12) * Math.PI; shared.uDay.value = day;
    // Camera: at the eyes, or behind the right shoulder.
    if (b.climbing || Math.abs(b.y - this.rise) > 1.2) this.rise = b.y; else this.rise += (b.y - this.rise) * Math.min(1, dt * (b.onGround ? 13 : 60)); const eye = new THREE.Vector3(b.x, this.rise + 1.68, b.z), dir = new THREE.Vector3(-Math.sin(b.yaw) * Math.cos(b.pitch), Math.sin(b.pitch), -Math.cos(b.yaw) * Math.cos(b.pitch)), asp = innerWidth / innerHeight; if (this.cam.aspect !== asp) { this.cam.aspect = asp; this.cam.updateProjectionMatrix(); }
    if (this.driving && !this.third) { const h = car.spec.hip, s = Math.sin(car.yaw), c = Math.cos(car.yaw), f = h[0] + 0.05, r = h[2]; this.cam.position.set(car.x - s * f + c * r, h[1] + 0.73, car.z - c * f - s * r); }
    else if (this.driving) {
      // Behind the vehicle. Next to a building or a rack, look from higher up.
      const far = car.spec.cam, low = 1.5 + far * 0.17, room = (h: number) => this.room(new THREE.Vector3(b.x, h, b.z), dir, far); let h = low, d = room(h); for (const up of [2.5, 5]) if (d < far * 0.8) { const e = room(low + up); if (e > d + 1) { d = e; h = low + up; } } this.shoulder.y += (h - this.shoulder.y) * Math.min(1, dt * 3); d = Math.max(1.5, room(this.shoulder.y)); this.camDist += (d - this.camDist) * (d < this.camDist ? 1 : Math.min(1, dt * 4)); this.cam.position.set(b.x, this.shoulder.y, b.z).addScaledVector(dir, -this.camDist);
    }
    else if (this.third) {
      // Over the right shoulder. Next to a wall or a pipe, over the left one or from higher up, whichever leaves more room.
      const r = new THREE.Vector3(Math.cos(b.yaw), 0, -Math.sin(b.yaw)), from = (x: number, y: number) => { const o = eye.clone().addScaledVector(r, x); o.y += y; return o; }, room = (x: number, y: number) => this.room(from(x, y), dir, 4.6);
      let bx = 0.55, by = 0.25, bd = room(bx, by); if (bd < 2.6) for (const [x, y] of [[-0.55, 0.25], [0, 0.9]]) { const d = room(x, y) - (this.shoulder.goal === x ? 0 : 0.7); if (d > bd) { bd = d; bx = x; by = y; } } this.shoulder.goal = bx; this.shoulder.x += (bx - this.shoulder.x) * Math.min(1, dt * 7); this.shoulder.y += (by - Math.min(1, this.shoulder.y)) * Math.min(1, dt * 7); this.shoulder.y = Math.min(1, this.shoulder.y);
      const d = Math.max(0.2, room(this.shoulder.x, this.shoulder.y)); this.camDist += (d - this.camDist) * (d < this.camDist ? 1 : Math.min(1, dt * 6)); this.cam.position.copy(from(this.shoulder.x, this.shoulder.y)).addScaledVector(dir, -this.camDist);
    }
    else this.cam.position.copy(eye).add(new THREE.Vector3(0, Math.sin(this.man.anim.phase * Math.PI * 4) * 0.02 * Math.min(1, b.speed / 4), 0));
    if (!this.driving) this.animate(dt, dir, ox, oz);
    this.cam.lookAt(this.cam.position.clone().add(dir)); this.cam.updateMatrixWorld(); this.sky.position.copy(this.cam.position);
    const sd = new THREE.Vector3(-Math.cos(a) * 0.9 * (day > 0.02 ? 1 : 0) - 0.25, 0.35 + 0.6 * Math.max(0, Math.sin(a)), 0.45).normalize(); this.sun.position.set(b.x, b.y, b.z).addScaledVector(sd, 120); this.sun.target.position.set(b.x, b.y, b.z); this.sun.target.updateMatrixWorld(); (this.sky.material as THREE.ShaderMaterial).uniforms.uSun.value.copy(sd);
    this.sun.intensity = 0.22 + 3.1 * day; this.sun.color.set(day < 0.05 ? '#7f9bd0' : '#fff0d8'); this.hemi.intensity = 0.2 + 0.4 * day; this.scene.environmentIntensity = 0.06 + 0.56 * day; (this.scene.fog as THREE.Fog).color.setRGB(0.035 + 0.665 * day, 0.045 + 0.7 * day, 0.075 + 0.705 * day);
    const lp = this.lamps.material as THREE.PointsMaterial; lp.opacity = 1 - day; if ((this.lampClock -= dt) <= 0) { this.lampClock = 0.3; this.near6 = this.lampAt.map(p => [p, p.distanceToSquared(this.cam.position)] as const).filter(p => p[1] < 4900).sort((p, q) => p[1] - q[1]).slice(0, 6).map(p => p[0]); } const inside = this.wall.item && Math.hypot(b.x - this.wall.item.x, b.z - this.wall.item.z) < 9; this.bulbs.forEach((q, i) => { const p = this.near6[i]; q.color.set(inside ? '#fff3e0' : '#ffc27a'); q.intensity = p ? (inside ? 34 : (1 - day) * 130) : 0; if (p) q.position.copy(p); });
    const water = (innerHeight * this.r.getPixelRatio()) / (2 * Math.tan((this.cam.fov * Math.PI) / 360)); this.land.frame(this.cam.position); this.scenery.frame(this.cam, dt, speed > 0, this.q); const view = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(this.cam.projectionMatrix, this.cam.matrixWorldInverse)), ball = new THREE.Sphere(), aim = dir.clone(); aim.y = Math.max(-0.1, aim.y + 0.2); aim.normalize(); if ((this.call -= dt) <= 0) { this.call = 0.5; this.traffic.dispatch(b, this.site, this.calls(w)); }
    this.traffic.frame(Math.min(dt, 0.05), day, this.cam.position, this.driving ? null : { x: b.x, z: b.z, speed: b.speed }, this.driving, this.q.detail, speed > 0, { fires: w.disasters.flatMap(d => this.fx.seat(w, d)?.at ?? []), aim, seen: (x, z, r) => view.intersectsSphere(ball.set(new THREE.Vector3(x, 1.2, z), r)), player: this.man, steer: inp.side, turned }); if (this.driving) this.man.rig.by.head.scale.setScalar(this.third ? 1 : 0.001); this.wall.frame(w, this.clock, b); this.jet.src = this.traffic.stream; this.jet.frame(dt, dir, water); this.clamps(w); this.gate.frame(dt, [b, ...this.traffic.movers]);
    let fire = 0; this.building = 0; w.machines.forEach((m, i) => {
      const v = this.mviews[i], away = Math.hypot(v.group.position.x - this.cam.position.x, v.group.position.z - this.cam.position.z);
      if (v.site) { v.site.update(m.built, this.clock, speed > 0); v.beacon.color.set('#58d6ff'); if (v.flame) v.flame.visible = v.glow!.visible = false; if (v.roof) v.roof.visible = false; if (m.built < 1) { this.building = Math.max(this.building, 1 - away / 90); return; } v.site.dispose(); v.group.remove(v.site.group); v.site = undefined; this.version = -1; if (v.flame) v.flame.visible = v.glow!.visible = true; if (v.roof) v.roof.visible = true; }
      v.body.geometry = v.lods[away > this.q.detail ? 2 : away > this.q.detail * 0.3 ? 1 : 0] ?? v.lods[0]; v.body.material = this.xray ? this.glass : v.surface; v.body.castShadow = !this.xray;
      if (v.hero) { const run = speed && !w.incidents.some(i => i.kind === 'furnace' && i.machine === m.id) ? Math.min(1, m.util * 1.3) : 0, u = v.hero.uniforms; u.uRun.value += (run - u.uRun.value) * Math.min(1, dt * 1.5); u.uSpin.value += dt * 9 * u.uRun.value; this.fx.paint(w, m, u); } v.beacon.color.set(LEVEL[m.level]); for (const c of v.cores) { c.visible = this.xray; (c.material as THREE.ShaderMaterial).uniforms.uRun.value = speed ? Math.min(1, m.util * 1.3) : 0; }
      if (v.roof) { v.roof.visible = m.damage < 0.35 || m.mend > 0.6; const f = vol(m.ins[0].m) / 150; v.roof.position.y = (0.2 + f * 1.5) * TILE; (v.roof.material as THREE.MeshStandardMaterial).color.set(f > 0.001 ? describe(m.ins[0].m).color : '#77746c'); }
      if (v.flame && v.glow) { const p = Math.min(1, m.inFlow[0] / 2.5), on = Math.max(m.inFlow[0] > 0.02 ? 0.35 + 0.65 * p : 0.12, w.surge * 1.9); (v.flame.material as THREE.ShaderMaterial).uniforms.uPower.value = Math.min(1, on * 2); v.flame.scale.setScalar(on * 1.1 + 0.08); v.flame.rotation.y = Math.atan2(this.cam.position.x - v.flame.position.x, this.cam.position.z - v.flame.position.z); (v.glow.material as THREE.ShaderMaterial).uniforms.uPower.value = on * (0.2 + 0.5 * (1 - day)); v.glow.quaternion.copy(this.cam.quaternion); if (on > fire) { fire = on; this.flareLight.position.copy(v.glow.position); } }
    }); this.flareLight.intensity = fire > 0.2 ? fire * (0.9 + 0.1 * Math.sin(this.clock * 13)) * (1 - 0.8 * day) * 2600 : 0;
    w.links.forEach((l, i) => { const v = this.lviews[i], on = l.flow > 0.02, u = v.mat.uniforms; v.phase += dt * Math.min(3, speed) * (on ? 0.2 + Math.min(1, l.flow / 25) * 0.7 : 0); u.uPhase.value = v.phase; u.uFlow.value = on ? l.flow : 0; u.uLit.value = sel === l ? 0.7 : this.lit.has(l.id) ? 0.35 + 0.3 * Math.sin(this.clock * 4) : 0; u.uColor.value.set(vol(l.sample) > 1e-6 ? describe(l.sample).color : '#77736a'); });
    const pw = this.plume.geometry.getAttribute('aPower') as THREE.BufferAttribute; for (const o of this.owners) for (let i = 0; i < o.n; i++) pw.setX(o.from + i, o.m ? Math.min(1, o.m.util * o.power) : speed ? o.power : 0); pw.needsUpdate = true; (this.plume.material as THREE.ShaderMaterial).uniforms.uScale.value = (innerHeight * this.r.getPixelRatio()) / (2 * Math.tan((this.cam.fov * Math.PI) / 360));
    this.jobs(w); this.fx.update(w, speed ? dt : 0, this.cam, day); this.fx.rattle(this.cam, this.cam.position.distanceTo(this.fx.epicentre)); this.r.render(this.scene, this.cam);
  }
}
