/** The land: one ground surface with roads, yards, grass, a shore, and hills, plus the water and the grass around your feet. */
import * as THREE from 'three';
import { NOISE as SOFT, shared } from '../render/shaders';
import { W } from '../sim/world';
import { TILE } from './asset';
import { GH, GW, HIGHWAY, Layout, PAD, RAIL, SHORE } from './layout';

/** The shared noise repeats visibly on close ground, so this one mixes whole numbers instead. */
const NOISE = SOFT.replace(/float hash\(vec2 p\)\{[^}]*\}/, 'float hash(vec2 p){ uvec2 q=uvec2(ivec2(floor(p)))*uvec2(1597334673u,3812015801u); uint n=(q.x^q.y)*1597334673u; n^=n>>15; n*=2246822519u; return float(n>>8)*(1./16777215.); }');
export const WATER = -2.2, FAR_BANK = SHORE + 330;
const sm = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** Height of the land in metres. Flat where you can build and where roads and rails run. */
export function height(x: number, z: number) {
  const out = Math.max(-PAD * TILE - x, x - (W + PAD) * TILE, -PAD * TILE - z, 0), flat = sm(10, 40, Math.abs(x - (HIGHWAY + 0.5) * TILE)) * sm(10, 40, Math.abs(z - (RAIL + 0.5) * TILE)), hills = sm(0, 260, out) * flat * (9 + 8 * Math.sin(x * 0.011 + 1) * Math.sin(z * 0.009) + 5 * Math.sin(x * 0.023 + z * 0.017));
  if (z < SHORE) return hills * sm(0, 160, SHORE - z); const mid = SHORE + 160; return z < mid ? -8 * sm(0, 26, z - SHORE) : -8 + 10.5 * sm(FAR_BANK - 26, FAR_BANK + 20, z);
}
const ROADS = /* glsl */`uniform sampler2D uTiles;
vec4 tileAt(vec2 g){ return texelFetch(uTiles,ivec2(clamp(floor(g),vec2(0.),vec2(${GW - 1}.,${GH - 1}.))),0); }
float sminr(float a,float b){ float h=max(3.2-abs(a-b),0.)/3.2; return min(a,b)-h*h*.8; }
/* Distance to the middle of the road, and the direction it runs when it is straight. */
float roadAt(vec2 w,out float straight,out vec2 q){ vec2 g=w/8.+${PAD}.; int m=int(tileAt(g).r*255.+.5); q=(fract(g)-.5)*8.; float d=99.; straight=m==5?1.:m==10?2.:0.; if(m==0) return d;
  bool n=(m&1)!=0,e=(m&2)!=0,s=(m&4)!=0,o=(m&8)!=0; if(n) d=min(d,q.y<0.?abs(q.x):length(q)); if(s) d=min(d,q.y>0.?abs(q.x):length(q)); if(e) d=min(d,q.x>0.?abs(q.y):length(q)); if(o) d=min(d,q.x<0.?abs(q.y):length(q));
  if((q.y<0.?n:s)&&(q.x<0.?o:e)) d=sminr(abs(q.x),abs(q.y)); return d; }`;
/** Colours shared by the ground and the grass that stands on it. */
const GREEN = /* glsl */`vec3 green(vec2 w){ float a=fbm(w*.018),b=fbm(w*.11+30.); return mix(mix(vec3(.075,.115,.032),vec3(.135,.155,.055),a),vec3(.21,.185,.085),smoothstep(.5,.8,b)*.6); }`;

export class Ground {
  tiles = new THREE.DataTexture(new Uint8Array(GW * GH * 4), GW, GH); group = new THREE.Group(); private tufts: THREE.InstancedMesh; private tuftMat: THREE.ShaderMaterial; private water: THREE.Mesh;
  constructor() {
    this.tiles.magFilter = this.tiles.minFilter = THREE.NearestFilter; const uTiles = { value: this.tiles };
    const span = (lo: number, hi: number, step: number) => Array.from({ length: Math.round((hi - lo) / step) }, (_, i) => lo + i * step), xs = [...span(-1700, -340, 20), ...span(-340, 1100, 80), ...span(1100, 2520, 20)], zs = [...span(-1500, -320, 20), ...span(-320, SHORE - 16, 80), ...span(SHORE - 16, SHORE + 28, 2), ...span(SHORE + 28, FAR_BANK - 30, 40), ...span(FAR_BANK - 30, FAR_BANK + 26, 4), ...span(FAR_BANK + 26, FAR_BANK + 900, 60)];
    const pos: number[] = [], ix: number[] = []; for (const z of zs) for (const x of xs) pos.push(x, height(x, z), z); for (let j = 0; j < zs.length - 1; j++) for (let i = 0; i < xs.length - 1; i++) { const a = j * xs.length + i, b = a + xs.length; ix.push(a, b, a + 1, a + 1, b, b + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals();
    const m = new THREE.MeshStandardMaterial({ roughness: 1 }); m.onBeforeCompile = s => {
      s.uniforms.uTiles = uTiles; s.uniforms.uDay = shared.uDay; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vG; float gRough; ${NOISE}${ROADS}${GREEN}`).replace('#include <color_fragment>', /* glsl */`
        vec2 w=vG.xz; float dist=length(vG-cameraPosition), close=smoothstep(60.,6.,dist), big=fbm(w*.03), mid=fbm(w*.35), stone=mix(.5,noise(w*7.),close), fine=mix(.5,noise(w*29.),close); gRough=.96;
        vec2 wob=(vec2(noise(w*.7),noise(w*.7+50.))-.5)*2.6; int kind=int(tileAt((w+wob)/8.+${PAD}.).g*255.+.5), square=int(tileAt(w/8.+${PAD}.).g*255.+.5);
        vec3 grass=green(w)*(.72+.35*mid+.5*(fine-.5)+.3*(stone-.5)); vec3 gravel=vec3(.235,.215,.185)*(.62+.3*big+.35*mid); gravel*=1.+(stone-.5)*.75+(fine-.5)*.5; gravel=mix(gravel,grass,smoothstep(.62,.78,fbm(w*.22+70.))*.75);
        float oil=smoothstep(.64,.8,fbm(w*.13+90.)); gravel*=1.-.45*oil; vec3 c=kind==0?grass:gravel;
        if(square==2||square==3){ vec2 e=abs(fract(w/4.)-.5)*4.; float joint=1.-smoothstep(.02,.02+fwidth(w.x)+fwidth(w.y),min(2.-e.x,2.-e.y)); c=square==2?vec3(.33,.32,.295)*(.7+.35*mid+.2*(fine-.5))*(1.-.4*joint):vec3(.062,.063,.066)*(.8+.4*mid+.4*(fine-.5)); c=mix(c,c*.4,oil*.6); gRough=.88; }
        float sand=smoothstep(-.2,-1.,vG.y+mid-.5); c=mix(c,vec3(.33,.27,.18)*(.7+.4*mid+.3*(fine-.5)),sand); c*=mix(1.,.45,smoothstep(-1.5,-2.1,vG.y));
        float st; vec2 q; float d=roadAt(w,st,q), aa=max(fwidth(d),.01); if(d<4.){
          float shoulder=1.-smoothstep(2.9,3.7,d+(mid-.5)*1.4); c=mix(c,gravel*.9,shoulder*.8);
          vec3 tar=vec3(.052,.053,.056)*(.75+.35*big+.35*mid+.55*(fine-.5)*close); tar=mix(tar,vec3(.03),smoothstep(.62,.64,fbm(w*.11+11.))*.5); float track=smoothstep(.5,.0,abs(abs(d-1.4)-.75)); tar*=1.-.22*track; 
          vec2 along=st==1.?vec2(q.x,w.y):vec2(q.y,w.x); if(st>0.){ float mark=(1.-smoothstep(.07,.07+aa,abs(along.x)))*step(.45,fract(along.y/8.)); float edge=1.-smoothstep(.06,.06+aa,abs(d-2.5)); tar=mix(tar,vec3(.62,.42,.06)*(.7+.4*stone),mark*.85); tar=mix(tar,vec3(.52),edge*.6*smoothstep(.25,.6,mid+.2)); }
          float on=1.-smoothstep(2.8-aa,2.8+aa,d); c=mix(c,tar,on); gRough=mix(gRough,.8,on); }
        diffuseColor.rgb=c;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;');
    };
    const land = new THREE.Mesh(g, m); land.receiveShadow = true; land.frustumCulled = false; this.group.add(land);
    const sea = new THREE.MeshStandardMaterial({ color: '#16302f', roughness: 0.09, metalness: 0.1 }); sea.onBeforeCompile = s => {
      s.uniforms.uTime = shared.uTime; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=(modelMatrix*vec4(position,1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vG; uniform float uTime; ${NOISE} float swell(vec2 p){ return fbm(p*.09+vec2(uTime*.10,uTime*.05))*1.3+fbm(p*.5-vec2(uTime*.25,uTime*.12))*.3; }`)
        .replace('#include <normal_fragment_maps>', `{ vec2 p=vG.xz; float e=.35, far=smoothstep(420.,20.,length(vG-cameraPosition)); float h0=swell(p), hx=swell(p+vec2(e,0.)), hz=swell(p+vec2(0.,e)); vec3 n=normalize(vec3((h0-hx)/e*.42*(.25+far),1.,(h0-hz)/e*.42*(.25+far))); normal=normalize((viewMatrix*vec4(n,0.)).xyz); }`);
    };
    this.water = new THREE.Mesh(new THREE.PlaneGeometry(4300, 420).rotateX(-Math.PI / 2).translate(400, WATER, SHORE + 165), sea); this.water.receiveShadow = true; this.group.add(this.water);
    // Grass blades stay around the camera: the shader wraps them and hides the ones that fall on roads and gravel.
    const N = 22000, blades: number[] = [], bi: number[] = []; for (let i = 0; i < 5; i++) { const a = i * 1.3, r = 0.05, x = Math.cos(a) * r, z = Math.sin(a) * r, n = blades.length / 3, dx = -Math.sin(a) * 0.011, dz = Math.cos(a) * 0.011; blades.push(x - dx, 0, z - dz, x + dx, 0, z + dz, x * 2.9, 1, z * 2.9); bi.push(n, n + 1, n + 2); }
    const tg = new THREE.InstancedBufferGeometry(); tg.setAttribute('position', new THREE.Float32BufferAttribute(blades, 3)); tg.setIndex(bi); const seed = new Float32Array(N * 3); for (let i = 0; i < N * 3; i++) seed[i] = Math.random(); tg.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seed, 3));
    this.tuftMat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, fog: false, uniforms: { ...shared, uTiles, uEye: { value: new THREE.Vector3() }, uSize: { value: 52 }, uFog: { value: new THREE.Color() } },
      vertexShader: /* glsl */`attribute vec3 aSeed; uniform vec3 uEye; uniform float uSize,uTime; varying vec3 vC; varying float vH; ${NOISE}${ROADS}${GREEN}
        void main(){ vec2 w=uEye.xz+(fract(aSeed.xy-uEye.xz/uSize)-.5)*uSize; float st; vec2 q; float d=roadAt(w,st,q), kind=tileAt(w/8.+${PAD}.).g*255.; float away=length(w-uEye.xz)/(uSize*.5); float keep=step(3.2,d)*step(kind,.5)*step(w.y,${SHORE}.+3.)*smoothstep(1.,.7,away)*step(.25,fbm(w*.2)+aSeed.z*.2); float yard=step(.5,kind)*step(kind,1.5)*step(3.2,d)*step(.60,fbm(w*.22+70.)); keep=max(keep,yard*smoothstep(1.,.7,away));
          float tall=(.05+.09*aSeed.z*aSeed.z+.16*smoothstep(.45,.7,fbm(w*.07)))*keep, a=aSeed.z*40., c=cos(a), s=sin(a); vec3 p=vec3(position.x*c-position.z*s,0.,position.x*s+position.z*c)*(1.+aSeed.x)*1.2; float sway=sin(uTime*1.7+w.x*.35+w.y*.2)*.10*position.y; vec4 mv=viewMatrix*vec4(w.x+p.x+sway*tall*3.,position.y*tall-.01,w.y+p.z,1.); if(keep<=0.) mv=vec4(0.,0.,9.,1.);
          vC=green(w)*(1.+.5*aSeed.x); vH=position.y; gl_Position=projectionMatrix*mv; }`,
      fragmentShader: /* glsl */`uniform float uDay; varying vec3 vC; varying float vH; void main(){ gl_FragColor=vec4(vC*mix(.9,1.7,vH)*mix(.05,1.,uDay),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    this.tufts = new THREE.Mesh(tg, this.tuftMat) as unknown as THREE.InstancedMesh; tg.instanceCount = N; this.tufts.frustumCulled = false; this.group.add(this.tufts);
  }
  lay(l: Layout) { const d = this.tiles.image.data as Uint8Array; for (let i = 0; i < GW * GH; i++) { d[i * 4] = l.roads[i]; d[i * 4 + 1] = l.ground[i]; d[i * 4 + 3] = 255; } this.tiles.needsUpdate = true; }
  quality(n: number) { this.tufts.visible = n > 0; (this.tufts.geometry as unknown as THREE.InstancedBufferGeometry).instanceCount = n; }
  frame(eye: THREE.Vector3) { this.tuftMat.uniforms.uEye.value.copy(eye); }
}
