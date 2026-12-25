/**
 * Detailed unit models made in Blender (see assets/blender). Each file holds three detail levels.
 * One material draws a whole unit: a surface class on each vertex picks paint, cladding, concrete, and so on,
 * and the wear, dirt, and panel seams are computed in the shader, so there are no texture files.
 */
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import type { Core, Model } from './models';
import { shared } from './shaders';

export const heroes = new Map<string, Model>();

export async function bytes(url: string) {
  // The single-file build inlines models as data: URLs, which some hosts will not let a page fetch.
  if (url.startsWith('data:')) { const s = atob(url.slice(url.indexOf(',') + 1)), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a.buffer; }
  return (await fetch(url)).arrayBuffer();
}
function geometry(mesh: THREE.Mesh) {
  const src = mesh.geometry, p = src.attributes.position, pos = new Float32Array(p.count * 3), v = new THREE.Vector3(), g = new THREE.BufferGeometry(); mesh.updateMatrixWorld(true);
  for (let i = 0; i < p.count; i++) v.fromBufferAttribute(p, i).applyMatrix4(mesh.matrixWorld).toArray(pos, i * 3);
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(src.index);
  for (const [name, from] of [['normal', 'normal'], ['uv', 'uv'], ['color', 'color'], ['surf', '_surf']]) g.setAttribute(name, src.attributes[from]);
  for (const n of ['skinIndex', 'skinWeight']) if (src.attributes[n]) g.setAttribute(n, src.attributes[n]);
  g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
/** Unpack one model file: a compressed glTF, usually with gzip around it. */
export async function readHero(file: ArrayBuffer): Promise<Model> {
  const glb = new Uint8Array(file)[0] === 0x1f ? await new Response(new Blob([file]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : file, { scene } = await loader.parseAsync(glb, ''), x = scene.userData as Pick<Model, 'cores' | 'stacks' | 'lamps' | 'top' | 'flare' | 'bones'>;
  const lods = [0, 1, 2].map(i => geometry(scene.getObjectByName(`lod${i}`) as THREE.Mesh)); return { geo: lods[1], lods, cores: x.cores, stacks: x.stacks, lamps: x.lamps, top: x.top, flare: x.flare, bones: x.bones };
}
/** Load every detailed model. A unit whose file fails to load keeps its simple shape. */
export async function loadHeroes() {
  // Listed in here, not at the top, so the model viewer can leave them out of its page.
  const files = Object.entries(import.meta.glob<string>('../../assets/models/*.glbz', { query: '?url', import: 'default', eager: true }));
  await Promise.all(files.map(async ([path, url]) => {
    const type = path.slice(path.lastIndexOf('/') + 1, -5);
    try { heroes.set(type, await readHero(await bytes(url))); } catch (e) { console.warn(`Model for ${type} could not be loaded`, e); }
  }));
}
/** Floating roof of a tank, in tiles. The game slides it up and down with the level. */
export function tankRoof() {
  const r = 1.238, p = [[0, 0.03], [r * 0.82, 0.012], [r * 0.83, 0.05], [r * 0.985, 0.06], [r, 0.03], [r, -0.03]].map(q => new THREE.Vector2(...(q as [number, number]))).reverse(), parts: THREE.BufferGeometry[] = [new THREE.LatheGeometry(p, 72)];
  for (let i = 0; i < 12; i++) parts.push(new THREE.BoxGeometry(r * 0.8, 0.018, 0.02).translate(r * 0.42, 0.035, 0).rotateY((i * Math.PI) / 6)); for (let i = 0; i < 16; i++) parts.push(new THREE.CylinderGeometry(0.018, 0.018, 0.1, 6).translate(r * 0.9, 0.09, 0).rotateY((i * Math.PI) / 8)); parts.push(new THREE.CylinderGeometry(0.07, 0.07, 0.05, 16).translate(0.35, 0.05, 0.3));
  return mergeGeometries(parts)!;
}
/** Pick a detail level from how many screen pixels one tile covers. */
export const lodFor = (pxPerTile: number) => (pxPerTile > 62 ? 0 : pxPerTile > 30 ? 1 : 2);

const NOISE = /* glsl */`
float h13(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); }
float f3(vec3 p){ return n3(p)*.53+n3(p*2.1+7.)*.27+n3(p*4.3+19.)*.14+n3(p*8.7+3.)*.06; }
/* A line of half-width w around whole numbers of x. Fades to its average when it gets thinner than a pixel. */
float seam(float x,float w){ float fw=fwidth(x)+1e-5, d=abs(fract(x-.5)-.5); return mix(1.-smoothstep(w,w+fw,d),w*2.,smoothstep(.25,.8,fw)); }`;

const MAX_LAMPS = 20;
export interface HeroMaterial { material: THREE.MeshStandardMaterial; uniforms: { uRun: { value: number }; uSpin: { value: number }; uWet: { value: number }; /** Fire damage and glowing heat, 0 to 1, and the height in metres below which drones have finished repairs. */ uScorch: { value: number }; uHeat: { value: number }; uMend: { value: number } } }
export function heroMaterial(m: Model): HeroMaterial {
  const lamps = m.lamps.slice(0, MAX_LAMPS).map(l => new THREE.Vector3(...l)), count = lamps.length; while (lamps.length < MAX_LAMPS) lamps.push(new THREE.Vector3());
  const uniforms = { ...shared, uRun: { value: 1 }, uSpin: { value: 0 }, uWet: { value: 0 }, uScorch: { value: 0 }, uHeat: { value: 0 }, uMend: { value: -1 }, uLamp: { value: lamps }, uLamps: { value: count } }, material = new THREE.MeshStandardMaterial({ vertexColors: true });
  material.customProgramCacheKey = () => 'hero';
  material.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', /* glsl */`#include <common>
      attribute vec3 surf; uniform float uSpin; uniform float uScorch,uMend; ${NOISE.slice(0, NOISE.indexOf('/*'))} varying vec3 vP,vNo; varying vec2 vM,vW; flat varying float vC;`)
      .replace('#include <begin_vertex>', /* glsl */`#include <begin_vertex>
      vM=uv*128.; vW=surf.xy/255.; vC=surf.z; vNo=normal;
      if(surf.z>6.5&&surf.z<7.5){ vec2 o=vec2(vM.x-50.,50.-vM.y); float c=cos(uSpin),n=sin(uSpin); transformed.xz+=(vec2(c*o.x-n*o.y,n*o.x+c*o.y)-o)/8.; }
      vP=position*8.;
      if(uScorch>.35&&vP.y>uMend&&vP.y>.6){ /* blast damage: plates buckle and tall equipment leans */
        float d=smoothstep(.35,1.,uScorch)*smoothstep(uMend,uMend+3.,vP.y)*smoothstep(.6,3.,vP.y); vec3 q=vP*.55; vec3 b=vec3(n3(q),n3(q+31.),n3(q+67.))-.5; transformed+=(b*.62+(vec3(n3(vP*.09+5.),.5,n3(vP*.09+50.))-.5)*vP.y*.05)*d/8.; }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', /* glsl */`#include <common>
      uniform float uTime,uDay,uRun,uWet,uScorch,uHeat,uMend; uniform vec3 uLamp[${MAX_LAMPS}]; uniform int uLamps; varying vec3 vP,vNo; varying vec2 vM,vW; flat varying float vC; ${NOISE}
      float sRough,sMetal,sBump; vec3 sGlow;
      void surface(inout vec3 c){
        int k=int(vC+.5); float ao=k==2?mix(vW.x,1.,.45):vW.x, wear=vW.y, up=max(0.,normalize(vNo).y), wall=1.-abs(normalize(vNo).y);
        float big=f3(vP*.35), mid=f3(vP*1.7+11.), px=length(fwidth(vP)), fine=mix(n3(vP*22.),.5,smoothstep(.02,.09,px));
        float run=smoothstep(.52,.86,f3(vec3(vP.x*2.6,vP.y*.16,vP.z*2.6)))*wall; /* rain streaks */
        vec3 rust=mix(vec3(.17,.055,.018),vec3(.33,.13,.04),mid); float damage=0.; sRough=.5; sMetal=0.; sBump=0.; sGlow=vec3(0.);
        if(k==0){ sRough=.42+.2*mid; c*=.9+.2*mid; damage=smoothstep(.72,.90,mid*.8+fine*.12+wear*.24+run*.12+(1.-ao)*.12)*.9; }
        else if(k==1){ /* aluminium jacket over insulation: overlapping sheets with bands */
          vec2 g=vec2(vM.x/2.4+floor(vM.y/1.02)*.5,vM.y/1.02); float id=h13(vec3(floor(g),3.)), band=seam(g.y,.02), lap=seam(g.x,.008);
          c*=.86+.16*id+.10*(fine-.5); sMetal=.5; c*=1.12; sRough=.36+.09*id+.18*mid; c*=1.-.34*band-.2*lap; sBump=-(band+lap)*.012+(n3(vP*1.3+id*9.)-.5)*.02; c=mix(c,c*vec3(.62,.56,.48),run*.65); }
        else if(k==2){ /* open bar grating */
          vec2 g=abs(vNo.y)>.5?vP.xz:vM; float bar=max(seam(g.x*7.,.2),seam(g.y*2.2,.06)); c*=mix(.5,1.3,bar); sMetal=.6; sRough=.5; damage=smoothstep(.66,.85,mid)*.6; }
        else if(k==3){ c*=.62+.55*big+.16*(fine-.5); sRough=.92; float crack=seam(vP.x/6.+.5,.0035)+seam(vP.z/6.+.5,.0035); c*=1.-.55*min(1.,crack)*step(.7,up);
          float oil=smoothstep(.58,.78,f3(vP*.42+50.))*up; c=mix(c,vec3(.035,.03,.026),oil*.62); sRough=mix(sRough,.42,oil); c=mix(c,c*vec3(.55,.42,.32),run*.6); sBump=(fine-.5)*.01; }
        else if(k==4){ sMetal=.7; sRough=.40+.25*n3(vP*9.); c*=.82+.3*n3(vP*7.); damage=smoothstep(.68,.88,mid+wear*.12+(1.-ao)*.1)*.8; }
        else if(k==5){ /* furnace casing: paint scorched toward the top, plate seams */
          sRough=.68; float seams=max(seam(vM.x/1.8,.006),seam(vM.y/2.9,.004)); c*=(.78+.35*big)*(1.-.4*seams); c=mix(c,vec3(.12,.085,.06),smoothstep(.45,.9,big+vP.y*.012-.1)*.55); sBump=-seams*.01+(n3(vP*.9)-.5)*.03; damage=smoothstep(.70,.86,mid+run*.22+seams*.14+(1.-ao)*.08)*.8; }
        else if(k==6){ sMetal=.35; sRough=.72; float heat=n3(vec3(vP.x*.6,vP.y*.35,vP.z*.6)); c=mix(c*.55,rust*1.2,smoothstep(.42,.72,mid)*.6); c=mix(c,vec3(.075,.085,.12),smoothstep(.4,.75,heat)*.6); c*=1.-.4*run; }
        else if(k==8){ sGlow=vec3(1.,.74,.42)*7.*(1.-uDay); }
        else if(k==9){ float fl=.75+.25*n3(vec3(vP.x,uTime*7.,vP.z)); c=vec3(.05); sGlow=vec3(1.,.36,.07)*7.*uRun*fl; }
        else if(k==10){ float fin=seam(vM.x*9.,.24); c*=mix(.22,.85,fin); sMetal=.6; sRough=.5; }
        if(k!=8&&k!=9&&k!=1&&k!=6&&k!=3){ damage=clamp(damage+run*.22,0.,1.); c=mix(c,rust,damage*.85); sRough=mix(sRough,.9,damage); sMetal*=1.-damage; }
        float grime=smoothstep(.75,.15,ao)*(.5+.6*mid); c=mix(c,c*vec3(.42,.36,.30),grime*.55); sRough=mix(sRough,.85,grime*.5); sMetal*=1.-.5*grime;
        float dust=up*smoothstep(.35,.75,big)*.30*(1.-uWet); if(k!=9&&k!=8){ c=mix(c,vec3(.36,.29,.20),dust); sRough=mix(sRough,.95,dust); sMetal*=1.-dust; }
        if(uWet>0.){ float pool=k==3?smoothstep(.50,.55,f3(vP*.5+80.)+.09*uWet)*up*uWet:0.; c*=mix(1.,k==3?.48:.72,uWet); sRough=mix(sRough,min(sRough,.24),uWet*.85); sRough=mix(sRough,.03,pool); sBump*=1.-pool; c*=1.-.45*pool; }
        if(uScorch>.001&&vP.y>uMend){ /* soot climbs the walls, paint burns off to ash and bare rust, and hot metal glows */
          float climb=f3(vec3(vP.x*.5,vP.y*.11,vP.z*.5)), soot=smoothstep(.02,.32,uScorch*1.45-(1.-climb)*.95+.12*mid), ash=smoothstep(.55,.75,f3(vP*.8+60.))*smoothstep(.4,1.,uScorch);
          vec3 burnt=mix(vec3(.017,.015,.014),vec3(.055,.048,.043),fine*mid); burnt=mix(burnt,vec3(.21,.095,.045)*(.6+.6*mid),smoothstep(.62,.80,climb*.6+mid*.45)*(k==3?0.:.75)); burnt=mix(burnt,vec3(.27,.255,.24)*(.7+.5*fine),ash*(.25+.6*up));
          c=mix(c,burnt,soot*.96); sRough=mix(sRough,.96,soot); sMetal*=1.-soot; sGlow*=1.-soot*step(.3,uScorch); float vein=smoothstep(.60,.82,f3(vP*.62+vec3(0.,-uTime*.05,0.)))*smoothstep(.3,.65,mid);
          sGlow+=vec3(1.9,.30,.03)*vein*soot*uHeat*(k==3?.4:1.3)*(.8+.2*sin(uTime*3.+vP.y)); }
        if(uMend>0.) sGlow+=vec3(.3,.9,1.3)*smoothstep(.35,0.,abs(vP.y-uMend))*1.6;
      }`)
      .replace('#include <color_fragment>', '#include <color_fragment>\nsurface(diffuseColor.rgb);')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=sRough;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor=sMetal;')
      .replace('#include <normal_fragment_maps>', /* glsl */`{ vec3 q=-vViewPosition, dx=dFdx(q), dy=dFdy(q), r1=cross(dy,normal), r2=cross(normal,dx); float det=dot(dx,r1); vec2 dh=vec2(dFdx(sBump),dFdy(sBump))/8.; float lim=length(dx)+length(dy);
        dh=clamp(dh,-lim*.35,lim*.35); normal=normalize(abs(det)*normal-sign(det)*(dh.x*r1+dh.y*r2)); }`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=sGlow;')
      .replace('#include <aomap_fragment>', /* glsl */`{ float ao=vW.x; if(vC>1.5&&vC<2.5) ao=mix(ao,1.,.45); reflectedLight.indirectDiffuse*=ao; reflectedLight.indirectSpecular*=clamp(pow(ao+.15,1.5),0.,1.); reflectedLight.directDiffuse*=mix(.72,1.,ao); reflectedLight.directSpecular*=mix(.4,1.,ao);
        if(uDay<.98){ vec3 sum=vec3(0.), n=normalize(vNo); for(int i=0;i<uLamps;i++){ vec3 d=uLamp[i]*8.-vP; float l2=dot(d,d); sum+=vec3(1.,.66,.34)*max(0.,dot(n,d)/sqrt(l2)*.8+.2)/(1.+l2*.13); }
          reflectedLight.indirectDiffuse+=sum*(1.-uDay)*2.3*mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.33))),.2)*mix(.35,1.,ao); } }`);
  };
  return { material, uniforms };
}

/** Sky, horizon, and ground as a reflection source, so metal has something real to mirror. */
export function skyEnvironment(r: THREE.WebGLRenderer) {
  const s = new THREE.Scene(), dome = new THREE.Mesh(new THREE.SphereGeometry(50, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 vD; void main(){ vD=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 vD; ${NOISE} void main(){ vec3 d=normalize(vD); float y=d.y; vec3 sky=mix(vec3(.95,.93,.88),vec3(.20,.38,.72),smoothstep(0.,.65,y)); vec2 q=d.xz/max(.12,y); float cl=smoothstep(.48,.72,f3(vec3(q*.9,2.)))*smoothstep(.05,.3,y); sky=mix(sky,vec3(1.35),cl*.75);
      sky+=vec3(6.,5.,3.6)*pow(max(0.,dot(d,normalize(vec3(-.45,.75,.4)))),60.); vec3 land=vec3(.30,.235,.16)*(.7+.5*f3(d*9.)); float hz=smoothstep(-.02,.02,y); float mass=step(y,.10+.10*n3(vec3(atan(d.z,d.x)*7.,0.,4.))); gl_FragColor=vec4(mix(land,mix(sky,vec3(.22,.21,.20),mass*.8),hz),1.); }` }));
  s.add(dome); const g = new THREE.PMREMGenerator(r), t = g.fromScene(s, 0.01).texture; g.dispose(); return t;
}
