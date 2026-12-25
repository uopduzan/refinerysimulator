import * as THREE from 'three';

export const NOISE = /* glsl */`
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*noise(p); p=p*2.03+17.1; a*=.5; } return s; }`;

/** Shared time and daylight, so every shader agrees. */
export const shared = { uTime: { value: 0 }, uDay: { value: 1 } };

/** Site ground: packed earth with gravel, tire tracks, oil stains, and an optional build grid. */
export function groundMaterial() {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0 });
  const u = { uGrid: { value: 0 } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vG;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvG=(modelMatrix*vec4(position,1.)).xz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec2 vG; uniform float uGrid;${NOISE}`)
      .replace('#include <color_fragment>', /* glsl */`
        float big=fbm(vG*.09), fine=fbm(vG*1.7), grit=noise(vG*14.);
        vec3 earth=mix(vec3(.30,.215,.14),vec3(.47,.36,.24),big);
        earth*=.78+.34*fine; earth*=.93+.14*grit;
        float scrub=smoothstep(.55,.72,fbm(vG*.16+40.))*smoothstep(.35,.7,noise(vG*3.1));
        earth=mix(earth,vec3(.20,.23,.10)*(.7+.6*grit),scrub*.75);
        float stain=smoothstep(.66,.8,fbm(vG*.33+90.)); earth*=1.-.35*stain;
        vec2 e=min(vG,vec2(96.,60.)-vG); float inside=smoothstep(-.05,.05,min(e.x,e.y)); earth*=mix(.5,.86,inside);
        vec2 g=abs(fract(vG)-.5); float line=smoothstep(.47,.495,max(g.x,g.y));
        earth=mix(earth,vec3(.95,.86,.6),line*uGrid*.22*inside);
        diffuseColor.rgb=earth;`);
  };
  return { material: m, grid: u.uGrid };
}

/** Pipes: painted steel with bands of color that move at the speed of the flow. */
export function pipeMaterial() {
  return new THREE.ShaderMaterial({
    uniforms: { ...shared, uColor: { value: new THREE.Color('#888') }, uPhase: { value: 0 }, uFlow: { value: 0 }, uLit: { value: 0 } },
    vertexShader: /* glsl */`attribute float aDist; varying float vD; varying vec3 vN;
      void main(){ vD=aDist; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: /* glsl */`uniform vec3 uColor; uniform float uPhase,uFlow,uDay,uLit; varying float vD; varying vec3 vN;
      void main(){
        float l=.42+.62*max(0.,dot(normalize(vN),normalize(vec3(-.45,.8,.35))));
        float spec=pow(max(0.,dot(normalize(vN),normalize(vec3(-.25,.92,.55)))),26.);
        float x=fract(vD*.55-uPhase); float band=smoothstep(.0,.1,x)*smoothstep(.55,.32,x);
        vec3 steel=mix(vec3(.42,.41,.39),uColor,.42);
        vec3 c=mix(steel,uColor*1.08,band*step(.001,uFlow));
        c*=l*mix(.42,1.,uDay); c+=spec*.28*mix(.4,1.,uDay); c+=uColor*band*step(.001,uFlow)*(1.-uDay)*.35; c+=uLit*vec3(.5,.42,.18);
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }`,
  });
}

/** Flare flame, drawn on an upright card. */
export function flameMaterial() {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { ...shared, uPower: { value: 0 } },
    vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: /* glsl */`uniform float uTime,uPower; varying vec2 vU; ${NOISE}
      void main(){ vec2 p=vec2((vU.x-.5)*2.,vU.y); float t=uTime*1.7;
        p.x+=(fbm(vec2(p.y*2.2-t*1.4,t*.4))-.47)*1.2*p.y; p.x-=p.y*p.y*.28;
        float w=.34*(1.-p.y)*(.35+.65*smoothstep(0.,.18,p.y))+.02; float n=fbm(vec2(p.x*3.,p.y*2.6-t*2.));
        float b=smoothstep(1.,.1,abs(p.x)/w+(n-.35)*p.y*1.8); b*=smoothstep(1.,.55,p.y+.25*(n-.4));
        vec3 c=mix(vec3(1.,.25,.03),vec3(1.,.82,.36),smoothstep(.2,.95,b)); c=mix(c,vec3(1.,.97,.85),smoothstep(.75,1.,b)*(1.-p.y));
        gl_FragColor=vec4(c*b*1.5*uPower,b*uPower); }`,
  });
}
export function glowMaterial(color: string) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, uniforms: { uColor: { value: new THREE.Color(color) }, uPower: { value: 0 } },
    vertexShader: `varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform vec3 uColor; uniform float uPower; varying vec2 vU; void main(){ float d=length(vU-.5)*2.; float a=pow(max(0.,1.-d),2.4)*uPower; gl_FragColor=vec4(uColor*a,a); }`,
  });
}

/** Steam and stack plumes. Each point carries its own origin, birth offset, and strength. */
export function plumeMaterial() {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { ...shared, uScale: { value: 1 } },
    vertexShader: /* glsl */`attribute float aSeed; attribute float aPower; uniform float uTime,uScale; varying float vA; varying float vS;
      void main(){ float a=fract(uTime*.16+aSeed); vec3 p=position; p.y+=a*3.4; p.x+=a*a*2.4+sin(aSeed*40.+a*5.)*.22*a; p.z-=a*.5;
        vA=aPower*smoothstep(0.,.08,a)*pow(1.-a,1.6); vS=aSeed; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); gl_PointSize=(.5+a*2.2)*uScale; }`,
    fragmentShader: /* glsl */`uniform float uDay; varying float vA; varying float vS; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=smoothstep(1.,.0,d)*vA*.34; gl_FragColor=vec4(vec3(mix(.35,.93,uDay)),a); }`,
  });
}

/** What the X-ray view shows inside a vessel: hot at the bottom, cool at the top, vapor rising. */
export function coreMaterial(hot: string, cool: string) {
  return new THREE.ShaderMaterial({
    transparent: true, uniforms: { ...shared, uHot: { value: new THREE.Color(hot) }, uCool: { value: new THREE.Color(cool) }, uRun: { value: 0 } },
    vertexShader: `varying vec2 vU; varying vec3 vN; void main(){ vU=uv; vN=normalMatrix*normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: /* glsl */`uniform float uTime,uRun; uniform vec3 uHot,uCool; varying vec2 vU; varying vec3 vN; ${NOISE}
      void main(){ vec3 c=mix(uHot,uCool,smoothstep(0.,1.,vU.y)); float tray=smoothstep(.42,.5,abs(fract(vU.y*9.)-.5));
        float up=smoothstep(.62,.75,noise(vec2(vU.x*26.,vU.y*16.-uTime*2.6*uRun)));
        c=mix(c*.55,c*1.3,uRun); c+=up*.38*uRun; c*=1.-.45*tray; c*=.65+.45*abs(normalize(vN).z); gl_FragColor=vec4(c,.96);
        #include <colorspace_fragment>
      }`,
  });
}
