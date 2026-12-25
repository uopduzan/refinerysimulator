/** Things on the site you can use: the control room wall, firewater monitors, and the gate. */
import * as THREE from 'three';
import { shared } from '../render/shaders';
import { unit } from '../sim/units';
import { World } from '../sim/world';
import type { Item, Layout } from './layout';

const COLOR: Record<string, string> = { ok: '#59d98a', warn: '#ffb02e', bad: '#ff5a45', idle: '#7f8a90' };
/** The big screens in the control room. They show the running plant. */
export class Wall {
  private c = document.createElement('canvas'); private tex: THREE.CanvasTexture; mesh: THREE.Mesh; private at = -9; item: Item | null = null;
  constructor() { this.c.width = 2048; this.c.height = 464; this.tex = new THREE.CanvasTexture(this.c); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 8; this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(12.8, 2.9), new THREE.MeshBasicMaterial({ map: this.tex, toneMapped: false })); this.mesh.visible = false; }
  lay(l: Layout) { const i = (this.item = l.items.find(i => i.name === 'control') ?? null); this.mesh.visible = !!i; if (i) { const p = this.to(0, -5.02); this.mesh.position.set(p.x, 2.47, p.z); this.mesh.rotation.y = i.turn; } }
  /** From the building's own metres (south is +z) to the site. */
  to(x: number, z: number) { const i = this.item!, c = Math.cos(i.turn), s = Math.sin(i.turn); return { x: i.x + x * c + z * s, z: i.z - x * s + z * c }; }
  frame(w: World, clock: number, eye: { x: number; z: number }) {
    if (!this.item || clock - this.at < 1 || Math.hypot(eye.x - this.item.x, eye.z - this.item.z) > 45) return; this.at = clock; const g = this.c.getContext('2d')!, font = (n: number, b = 600) => (g.font = `${b} ${n}px "Barlow Semi Condensed", "Arial Narrow", sans-serif`), t = (s: string, x: number, y: number, c = '#d6e4e8') => { g.fillStyle = c; g.fillText(s, x, y); };
    g.fillStyle = '#0b1518'; g.fillRect(0, 0, 2048, 464); g.textBaseline = 'middle'; g.fillStyle = '#12252b'; g.fillRect(0, 0, 2048, 64); font(40, 700); t('Plant overview', 28, 34); g.textAlign = 'right'; t(`Day ${Math.floor(w.day) + 1}   $${Math.round(w.cash).toLocaleString('en-US')}k`, 2020, 34, '#ffd27a'); g.textAlign = 'left';
    const list = w.machines, cols = Math.min(5, Math.max(1, Math.ceil(list.length / 9))), cw = 2048 / cols; list.slice(0, cols * 9).forEach((m, i) => { const x = Math.floor(i / 9) * cw + 28, y = 92 + (i % 9) * 42; g.fillStyle = COLOR[m.level]; g.beginPath(); g.arc(x + 8, y, 8, 0, 7); g.fill(); font(26); t(unit(m.type).name, x + 28, y, '#c4d3d8'); const bw = cw * 0.26, bx = x + cw - bw - 60; g.fillStyle = '#1d343b'; g.fillRect(bx, y - 9, bw, 18); g.fillStyle = COLOR[m.level]; g.fillRect(bx, y - 9, bw * Math.min(1, m.util), 18); }); if (!list.length) { font(34); t('No units running yet. Build your first one from the blueprint.', 28, 130, '#9fb2b8'); } this.tex.needsUpdate = true;
  }
}

/** Water from a firewater monitor, aimed by whoever holds it. */
export class Jet {
  points: THREE.Points; /** The monitor someone is holding. */ item: Item | null = null; /** Where the water leaves, and which way. */ src: { from: THREE.Vector3; dir: THREE.Vector3 } | null = null; private m: THREE.ShaderMaterial; power = 0;
  constructor() {
    const n = 1500, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aSeed', new THREE.Float32BufferAttribute(Array.from({ length: n * 3 }, () => Math.random()), 3));
    this.m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...shared, uScale: { value: 1 }, uDir: { value: new THREE.Vector3() }, uPower: { value: 0 } },
      vertexShader: /* glsl */`attribute vec3 aSeed; uniform float uTime,uScale,uPower; uniform vec3 uDir; varying float vA; void main(){ float a=fract(uTime*.42+aSeed.x), t=a*3.6; vec3 v=normalize(uDir+(aSeed-.5)*.055)*(33.+aSeed.y*3.)*uPower; vec3 p=position+v*t*(1.-.09*t)+vec3(0.,-4.9*t*t,0.); p+=(aSeed.zxy-.5)*a*a*5.; vA=smoothstep(0.,.02,a)*(1.-a*.75)*step(-.2,p.y+modelMatrix[3].y)*uPower; vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; gl_PointSize=min(220.,(.12+a*1.7)*uScale/max(.5,-mv.z)); }`,
      fragmentShader: /* glsl */`uniform float uDay; varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(mix(vec3(.16,.19,.23),vec3(.86,.93,.97),uDay),smoothstep(1.,.15,d)*vA*.42); }` });
    this.points = new THREE.Points(g, this.m); this.points.frustumCulled = false; this.points.renderOrder = 6; this.points.visible = false;
  }
  frame(dt: number, dir: THREE.Vector3, scale: number) {
    if (this.item) { const d = dir.clone(); d.y = Math.max(-0.1, d.y + 0.22); d.normalize(); this.src = { from: new THREE.Vector3(this.item.x + d.x * 0.8, 1.5, this.item.z + d.z * 0.8), dir: d }; }
    this.power += ((this.src ? 1 : 0) - this.power) * Math.min(1, dt * 3); this.points.visible = this.power > 0.03; if (this.src) { this.points.position.copy(this.src.from); this.m.uniforms.uDir.value.copy(this.src.dir); } this.m.uniforms.uPower.value = this.power; this.m.uniforms.uScale.value = scale;
  }
}

/** The arm across the entrance. It lifts for anyone who comes close. */
export class Gate {
  group = new THREE.Group(); private arm = new THREE.Group(); private up = 0;
  constructor() {
    const mat = (c: string) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.5 }), box = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.1, 0.4), mat('#e0a51c')); box.position.set(0, 0.55, -0.35); this.group.add(box, this.arm); this.arm.position.set(0, 1.05, 0);
    for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.14, 0.78), mat(i % 2 ? '#e9e6dd' : '#b3261c')); b.position.z = i * 0.78 + 0.2; this.arm.add(b); } this.group.traverse(o => { o.castShadow = true; });
  }
  lay(l: Layout) { this.group.visible = !!l.gate; if (l.gate) this.group.position.set(l.gate.x - 8, 0, l.gate.z - 3.3); }
  frame(dt: number, near: { x: number; z: number }[]) { const p = this.group.position, on = near.some(n => Math.abs(n.x - p.x) < 15 && Math.abs(n.z - p.z - 3) < 6); this.up += ((on ? 1 : 0) - this.up) * Math.min(1, dt * 2.2); this.arm.rotation.x = -this.up * 1.35; }
}

/** Burning product at a broken pipe: flames, smoke, steam where water lands, and the light they throw. */
export class Fire {
  group = new THREE.Group(); private flame: THREE.ShaderMaterial; private smoke: THREE.ShaderMaterial; light = new THREE.PointLight('#ff8a3a', 0, 70, 1.5); size = 0; wet = 0;
  constructor() {
    const pts = (n: number, m: THREE.ShaderMaterial, order: number) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('aSeed', new THREE.Float32BufferAttribute(Array.from({ length: n * 3 }, () => Math.random()), 3)); const p = new THREE.Points(g, m); p.frustumCulled = false; p.renderOrder = order; this.group.add(p); }, uni = () => ({ ...shared, uScale: { value: 1 }, uSize: { value: 0 }, uWet: { value: 0 } });
    this.flame = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: uni(), vertexShader: /* glsl */`attribute vec3 aSeed; uniform float uTime,uScale,uSize; varying float vA,vT; void main(){ float drip=step(.82,aSeed.z), a=fract(uTime*(.75+aSeed.y*.8)+aSeed.x*7.); vT=a; float h=pow(uSize,.6); vec3 p; float an=aSeed.y*43.+a*3.; if(drip>.5){ p=vec3((aSeed.x-.5)*.5,-a*a*5.2,(aSeed.y-.5)*.5); vA=.5*(1.-a); } else { float r=(1.-a*.75)*(.25+aSeed.x*.95)*h; p=vec3(cos(an)*r+sin(uTime*3.+a*6.+aSeed.x*4.)*.22*a,a*(2.2+aSeed.z*3.6)*h-.2,sin(an)*r+cos(uTime*2.3+a*5.)*.2*a); p.x+=a*a*1.3; vA=smoothstep(0.,.08,a)*pow(1.-a,1.3); }
        vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; gl_PointSize=min(340.,(drip>.5?.35:(1.5-a*.9)*h)*uScale/max(.8,-mv.z)); }`,
      fragmentShader: /* glsl */`uniform float uSize; varying float vA,vT; void main(){ vec2 q=gl_PointCoord-.5; q.y*=.8; float d=length(q)*2.; vec3 c=mix(vec3(1.,.72,.28),vec3(.95,.22,.03),smoothstep(.05,.7,vT+d*.25)); gl_FragColor=vec4(c*1.25,smoothstep(1.,.0,d)*vA*.42*min(1.,uSize*3.)); }` });
    this.smoke = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: uni(), vertexShader: /* glsl */`attribute vec3 aSeed; uniform float uTime,uScale,uSize; varying float vA,vS; void main(){ float a=fract(uTime*(.10+aSeed.y*.05)+aSeed.x*9.); vS=aSeed.z; vec3 p=vec3((aSeed.x-.5)*1.4+a*a*16.+sin(aSeed.y*30.+a*5.)*1.7*a,2.+a*21.,(aSeed.y-.5)*1.4-a*4.); vA=smoothstep(0.,.1,a)*pow(1.-a,1.4); vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; gl_PointSize=min(620.,(1.6+a*9.)*uScale/max(1.,-mv.z)); }`,
      fragmentShader: /* glsl */`uniform float uDay,uSize,uWet; varying float vA,vS; void main(){ float d=length(gl_PointCoord-.5)*2.; vec3 c=mix(vec3(.045,.04,.037),vec3(.82,.84,.86),step(vS,uWet*.85))*mix(.35,1.,uDay); gl_FragColor=vec4(c,smoothstep(1.,.1,d)*vA*.5*min(1.,uSize*2.5+uWet)); }` });
    pts(170, this.smoke, 5); pts(260, this.flame, 6); this.light.position.y = 1.5; this.group.add(this.light); this.group.visible = false;
  }
  /** `heat` 0 to 1, or nothing when it is out. */
  frame(dt: number, at: THREE.Vector3 | null, heat: number, hit: boolean, scale: number, clock: number) { this.size += ((at ? 0.25 + heat * 0.75 : 0) - this.size) * Math.min(1, dt * 2.5); this.wet += ((hit ? 1 : 0) - this.wet) * Math.min(1, dt * 1.6); if (at) this.group.position.copy(at); this.group.visible = this.size > 0.02; for (const m of [this.flame, this.smoke]) { m.uniforms.uSize.value = this.size; m.uniforms.uScale.value = scale; m.uniforms.uWet.value = this.wet; } this.light.intensity = this.size * 420 * (0.85 + 0.1 * Math.sin(clock * 17) + 0.05 * Math.sin(clock * 41)); }
}

/** A long pole with a clamp on its end, for sealing a pipe overhead from the ground. */
export class Pole {
  group = new THREE.Group(); private tube: THREE.Mesh; private inner: THREE.Mesh; private head = new THREE.Group(); private jaws: THREE.Object3D[] = [];
  constructor() {
    const m = (c: string, metal = 0.2, rough = 0.45) => new THREE.MeshStandardMaterial({ color: c, metalness: metal, roughness: rough }), add = (p: THREE.Object3D, g: THREE.BufferGeometry, q: THREE.Material) => { const e = new THREE.Mesh(g, q); e.castShadow = true; p.add(e); return e; };
    this.tube = add(this.group, new THREE.CylinderGeometry(0.021, 0.021, 1, 24).translate(0, 0.5, 0), m('#e9b016')); this.inner = add(this.group, new THREE.CylinderGeometry(0.015, 0.015, 1, 20).translate(0, 0.5, 0), m('#c9cdd0', 0.9, 0.25)); this.group.add(this.head); add(this.head, new THREE.CylinderGeometry(0.035, 0.028, 0.16, 24).translate(0, -0.42, 0), m('#2a2d30'));
    for (const s of [-1, 1]) { const j = new THREE.Object3D(); j.position.y = -0.33; const band = add(j, new THREE.TorusGeometry(0.31, 0.045, 14, 40, Math.PI * 0.92), m('#b3261c')); band.rotation.z = s > 0 ? -Math.PI / 2 : Math.PI / 2; band.position.y = 0.33; for (const k of [0.15, 0.5, 0.85]) { const a = -Math.PI / 2 + Math.PI * k, bolt = add(j, new THREE.CylinderGeometry(0.022, 0.022, 0.13, 12).rotateX(Math.PI / 2), m('#c9cdd0', 0.9, 0.3)); bolt.position.set(s * Math.cos(a) * 0.34, 0.33 + Math.sin(a) * 0.34, 0); } this.head.add(j); this.jaws.push(j); } this.group.visible = false;
  }
  /** From the lower hand up to the pipe. `done` closes the jaws. */
  set(hand: THREE.Vector3 | null, to: THREE.Vector3, done: number) { this.group.visible = !!hand; if (!hand) return; const d = to.clone().sub(hand), up = Math.min(1, done / 0.4), reach = Math.max(1.4, (d.length() - 0.42) * (0.55 + 0.45 * up)); d.normalize(); this.group.position.copy(hand).addScaledVector(d, -0.18); this.group.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); this.tube.scale.y = 1.7; this.inner.scale.y = reach + 0.18; this.head.position.y = reach + 0.6; const open = 0.75 * (1 - Math.min(1, Math.max(0, (done - 0.42) / 0.2))); this.jaws[0].rotation.z = open; this.jaws[1].rotation.z = -open; }
}
