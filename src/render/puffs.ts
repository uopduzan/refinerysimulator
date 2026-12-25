/**
 * Fire, smoke, gas, steam, and sparks as one sorted cloud of sprites.
 * Fire has to glow through smoke, and smoke has to cover fire, so both are drawn back to front in a single pass:
 * each sprite says how much light it adds and how much of the background it hides.
 */
import * as THREE from 'three';
import { shared } from './shaders';

export const FLAME = 0, SMOKE = 1, EMBER = 2, STEAM = 3, GAS = 4, FIREBALL = 5, DUST = 6, DROP = 7;
export interface Puff { k: number; p: THREE.Vector3; v: THREE.Vector3; life: number; /** Width in metres at birth and at the end. */ s0: number; s1: number; drag?: number; /** Upward push, or fall when negative, in m/s². */ lift?: number; pow?: number; /** How strongly fire lights it from below. */ glow?: number; delay?: number }

let noise: THREE.DataTexture | undefined;
/** Two seamless noise patterns, soft and stringy, calculated once at start. */
function noiseTexture() {
  if (noise) return noise; const N = 256, data = new Uint8Array(N * N * 4);
  const hash = (x: number, y: number, s: number) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  const at = (x: number, y: number, f: number, s: number) => { const u = (x / N) * f, v = (y / N) * f, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, p = a * a * (3 - 2 * a), q = b * b * (3 - 2 * b), h = (k: number, l: number) => hash((i + k) % f, (j + l) % f, s); return (h(0, 0) * (1 - p) + h(1, 0) * p) * (1 - q) + (h(0, 1) * (1 - p) + h(1, 1) * p) * q; };
  const layer = (seed: number, f0: number, ridge: boolean) => { const o = new Float32Array(N * N); let lo = 9, hi = -9; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let s = 0, a = 0.5, f = f0; for (let k = 0; k < 5; k++) { const n = at(x, y, f, seed + k); s += a * (ridge ? 1 - Math.abs(n * 2 - 1) : n); a *= 0.52; f *= 2; } o[y * N + x] = s; lo = Math.min(lo, s); hi = Math.max(hi, s); } return o.map(v => (v - lo) / (hi - lo)); };
  [layer(1, 4, false), layer(20, 5, true), layer(40, 8, false), layer(60, 3, true)].forEach((l, c) => l.forEach((v, i) => (data[i * 4 + c] = v * 255)));
  noise = new THREE.DataTexture(data, N, N); noise.wrapS = noise.wrapT = THREE.RepeatWrapping; noise.magFilter = THREE.LinearFilter; noise.minFilter = THREE.LinearMipmapLinearFilter; noise.generateMipmaps = true; noise.needsUpdate = true; return noise;
}
/** Color of burning gas from cool red to almost white, brighter than the screen so the tone curve rolls it off. */
export const HEAT = /* glsl */`vec3 heat(float h){ h=clamp(h,0.,1.); vec3 c=mix(vec3(.30,.022,.002),vec3(1.5,.23,.02),smoothstep(0.,.35,h)); c=mix(c,vec3(3.,1.05,.14),smoothstep(.28,.68,h)); return mix(c,vec3(4.6,3.1,1.45),smoothstep(.66,1.,h)); }`;
/** Turn a light value into screen color now, so overlapping sprites blend the way the screen shows them. */
export const SCREEN = /* glsl */`
  #include <tonemapping_fragment>
  #include <colorspace_fragment>`;

export class Puffs {
  mesh: THREE.Mesh; max: number; private list: (Puff & { age: number; seed: number; rot: number; spin: number; depth: number })[] = []; private a: THREE.InstancedBufferAttribute; private b: THREE.InstancedBufferAttribute; private c: THREE.InstancedBufferAttribute; private mat: THREE.ShaderMaterial; private geo = new THREE.InstancedBufferGeometry();
  /** `scale` is how long a metre is in the view. */
  constructor(private scale: number, private wind: THREE.Vector3, cap = 3200) {
    this.max = cap; const g = this.geo; g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const at = (n: string, k: number) => { const q = new THREE.InstancedBufferAttribute(new Float32Array(cap * k), k); q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, q); return q; }; this.a = at('iPos', 4); this.b = at('iVel', 4); this.c = at('iMix', 4); g.instanceCount = 0;
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, side: THREE.DoubleSide, uniforms: { ...shared, uNoise: { value: noiseTexture() }, uScale: { value: scale }, uThin: { value: 1 } },
      vertexShader: /* glsl */`attribute vec4 iPos,iVel,iMix; uniform float uScale; varying vec2 vUv,vOff; varying vec3 vSun; varying float vH,vNear; flat varying vec4 vMix; flat varying float vKind;
        void main(){ float size=iPos.w; vKind=floor(iVel.w+.5); vMix=iMix; vUv=position.xy; vec4 mv=modelViewMatrix*vec4(iPos.xyz,1.); mat3 R=mat3(viewMatrix); vec3 v=R*iVel.xyz; vec2 o=position.xy; float sp=length(v.xy);
          if(vKind<.5){ vec2 up=normalize(v.xy+vec2(0.,1e-3)); o=vec2(o.x*up.y+o.y*1.45*up.x,-o.x*up.x+o.y*1.45*up.y); }
          else if(vKind==2.||vKind==7.){ vec2 up=sp>1e-3?v.xy/sp:vec2(0.,1.); float len=1.+sp*(vKind==2.?.35:.22); o=vec2(o.x*up.y+o.y*len*up.x,-o.x*up.x+o.y*len*up.y); }
          else { float a=iMix.w*6.283; float c=cos(a),s=sin(a); o=mat2(c,s,-s,c)*o; }
          vOff=o; vec3 d=vec3(o*size,0.); vH=iPos.y+dot(vec3(viewMatrix[1][0],viewMatrix[1][1],viewMatrix[1][2]),d); vH/=max(.3,size*.35);
          mv.xyz+=d*uScale; vNear=projectionMatrix[3][3]>.5?1.:smoothstep(.15,1.,-mv.z/(size*uScale+.5)); vSun=R*normalize(vec3(-.45,.8,.35)); gl_Position=projectionMatrix*mv; }`,
      fragmentShader: /* glsl */`uniform sampler2D uNoise; uniform float uDay,uThin; varying vec2 vUv,vOff; varying vec3 vSun; varying float vH,vNear; flat varying vec4 vMix; flat varying float vKind; ${HEAT}
        void main(){ float t=vMix.x, sd=vMix.y, pw=vMix.z, d=dot(vUv,vUv), a=0., add=0.; vec3 c; vec2 off=vec2(sd*7.31,sd*3.17); int k=int(vKind);
          if(k==0){ /* flame: a tongue that thins and tears apart as it rises */
            float y=vUv.y*.5+.5; vec2 q=vec2(vUv.x*.20,vUv.y*.17-t*.42)+off; vec4 n=texture2D(uNoise,q); float x=vUv.x+(n.r-.5)*1.5*y; float f=texture2D(uNoise,q*2.3-vec2(0.,t*.5)).g;
            float w=mix(.86,.10,pow(y,.85))*smoothstep(-.02,.22,y); float body=1.-abs(x)/max(w,.01); float e=body*1.25-(1.-f)*(.35+.75*y+.8*t)-t*.35+.12;
            float den=smoothstep(0.,.42,e)*(1.-smoothstep(.72,1.,abs(vUv.x)))*smoothstep(1.,.8,y); float h=clamp(e*.80+.15-.42*y-.38*t+(f-.5)*.3,0.,1.); c=heat(h)*(.75+.5*pw); add=den*pw*smoothstep(0.,.08,t)*smoothstep(1.,.75,t)*smoothstep(.02,.34,h); a=add*mix(.35,.8,uDay); }
          else if(k==2){ float g=smoothstep(1.,0.,abs(vUv.x))*smoothstep(1.,.1,abs(vUv.y)); c=heat(.95-t*.55)*1.4; add=g*g*pw*(1.-t)*(.7+.3*sin(sd*90.+t*60.)); a=add*.5; }
          else if(k==7){ float g=smoothstep(1.,.1,abs(vUv.x))*smoothstep(1.,.0,abs(vUv.y)); c=mix(vec3(.10,.12,.15),vec3(.80,.88,.95),uDay); add=a=g*pw*(1.-t); }
          else { /* billows: a round shape eaten away by noise, lit like a solid surface */
            if(d>1.) discard; vec2 q=vUv*.21+off; vec4 n=texture2D(uNoise,q+vec2(t*.05,-t*.11)); float f=texture2D(uNoise,q*2.1+vec2(-t*.13,t*.09)).g, fine=texture2D(uNoise,q*6.1+vec2(t*.2,-t*.17)).b, m=n.r*.66+f*.22+fine*.12; float e=.012; vec2 gr=vec2(texture2D(uNoise,q+vec2(t*.05+e,-t*.11)).r-n.r,texture2D(uNoise,q+vec2(t*.05,-t*.11+e)).r-n.r)*4.;
            float cs=vOff.x*vUv.x+vOff.y*vUv.y, sn=vOff.y*vUv.x-vOff.x*vUv.y; gr=mat2(cs,sn,-sn,cs)*gr/max(d,.05); /* turn with the sprite */
            float den=smoothstep(0.,.5,(1.-d)*1.2-(1.-m)*(.62+.6*t)+.06); if(k==1) den*=mix((1.-d)*smoothstep(.2,.75,m),1.,smoothstep(.4,1.,vMix.z)); vec3 N=normalize(vec3(vOff-gr*1.3,sqrt(max(0.,1.-d))*.9+.12)); float sun=max(0.,dot(N,normalize(vSun))*.75+.25), sky=.5+.5*N.y, deep=smoothstep(.15,.85,n.r*.78+f*.12+fine*.1); vec3 lit=(vec3(1.35,1.2,1.)*sun*sun+vec3(.34,.40,.48)*sky)*mix(.05,1.,uDay);
            vec3 base=vec3(.045,.041,.038); float o=.9; if(k==1){ base=mix(base,vec3(.15,.14,.135),t); o=.92*pow(1.-t,1.15)*smoothstep(0.,.05,t); }
            else if(k==3){ base=vec3(.86,.89,.92); o=.42*pow(1.-t,1.3)*smoothstep(0.,.08,t); } else if(k==4){ base=vec3(.62,.66,.13); o=.30*(1.-t)*smoothstep(0.,.15,t); } else if(k==6){ base=vec3(.42,.33,.23); o=.72*pow(1.-t,1.4)*smoothstep(0.,.06,t); }
            c=base*lit*(.55+.75*deep);
            if(k==5){ base=vec3(.05,.043,.038); float h=1.10-t*1.95+(m-.5)*1.7+(1.-d)*.15; c=base*lit*(.5+.8*deep); float hot=smoothstep(.12,.62,h); c=mix(c,heat(min(.86,h*.80)),hot); o=smoothstep(1.,.62,t); }
            float under=smoothstep(.55,-.8,N.y)*(.55+.6*deep); if(k==1||k==6||k==3) c+=heat(.42)*under*max(0.,vMix.z-1.)*pow(max(0.,1.-t*2.2),2.)*mix(1.,.45,uDay);
            a=den*o*min(1.,pw)*(k==1||k==5?uThin:1.); add=a; }
          float ground=smoothstep(-.4,1.,vH); a*=vNear*ground; add*=vNear*ground; if(add<.003) discard; gl_FragColor=vec4(c,1.);
          ${SCREEN}
          gl_FragColor=vec4(gl_FragColor.rgb*add,a); }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 9;
  }
  get count() { return this.list.length; }
  set thin(v: number) { this.mat.uniforms.uThin.value = v; }
  clear() { this.list.length = 0; this.geo.instanceCount = 0; }
  add(p: Puff) { if (this.list.length >= this.max) return; this.list.push({ ...p, age: -(p.delay ?? 0), seed: Math.random() * 50, rot: Math.random(), spin: (Math.random() - 0.5) * 0.09, depth: 0 }); }
  update(dt: number, cam: THREE.Camera) {
    const l = this.list, W = this.wind, view = cam.matrixWorldInverse.elements, s = this.scale; let n = 0;
    for (const p of l) {
      p.age += dt; if (p.age >= p.life) continue; l[n++] = p; if (p.age < 0) { p.depth = -1e9; continue; }
      const k = Math.exp(-(p.drag ?? 0) * dt), v = p.v, windy = p.k === EMBER || p.k === DROP ? 0 : 1; v.x = W.x * windy + (v.x - W.x * windy) * k; v.z = W.z * windy + (v.z - W.z * windy) * k; v.y = v.y * k + (p.lift ?? 0) * dt; p.p.addScaledVector(v, dt); p.rot += p.spin * dt;
      if (p.p.y < 0.1 && (p.k === DROP || p.k === EMBER)) { p.age = Math.max(p.age, p.life - 0.05); p.p.y = 0.1; }
      p.depth = (view[2] * p.p.x + view[6] * p.p.y + view[10] * p.p.z) * s;
    }
    l.length = n; l.sort((a, b) => a.depth - b.depth); const A = this.a.array as Float32Array, B = this.b.array as Float32Array, C = this.c.array as Float32Array; let i = 0;
    for (const p of l) { if (p.age < 0) continue; const t = p.age / p.life, grow = 1 - (1 - t) * (1 - t), j = i++ * 4; A[j] = p.p.x; A[j + 1] = p.p.y; A[j + 2] = p.p.z; A[j + 3] = p.s0 + (p.s1 - p.s0) * grow; B[j] = p.v.x; B[j + 1] = p.v.y; B[j + 2] = p.v.z; B[j + 3] = p.k; C[j] = t; C[j + 1] = p.seed; C[j + 2] = (p.pow ?? 1) + (p.k === SMOKE || p.k === DUST || p.k === STEAM ? (p.glow ?? 0) : 0); C[j + 3] = p.rot; }
    this.geo.instanceCount = i; for (const q of [this.a, this.b, this.c]) { q.clearUpdateRanges(); q.addUpdateRange(0, i * 4); q.needsUpdate = true; } this.mesh.visible = i > 0;
  }
}
