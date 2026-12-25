/** Shared weather response for lit materials: wet darkening + gloss, puddles, snow on upward faces, night windows. Owner: env. */
import type * as THREE from 'three';
import type { Ctx } from './types.ts';
export interface EnvShading {
  /** 0..1 how much rain affects it */ wet?: number; /** 0..1 how much snow sticks */ snow?: number; key?: string; /** extra patch run after this one */ patch?: (s: THREE.WebGLProgramParametersWithUniforms) => void;
  /** 0..1 standing water with rain rings on level ground. Set it for streets, squares and paths; leave 0 for anything that moves. */ puddles?: number;
}
/** vec2 slope of rain rings at a world xz position. Expects uTime. */
export const RAIN_RINGS = /* glsl */`
vec2 envRings(vec2 p,float t){ vec2 s=vec2(0.); for(int k=0;k<2;k++){ vec2 q=p*(2.1+1.1*float(k))+float(k)*3.7,i=floor(q),f=q-i-.5; float h=fract(sin(dot(i,vec2(12.9898,78.233)))*43758.5453),a=fract(t*(.9+h*.5)+h*7.); vec2 r=f-(vec2(h,fract(h*57.))-.5)*.5; float l=length(r),e=l-a*.42; s+=r/max(l,.02)*sin(e*42.)*exp(-abs(e)*22.)*(1.-a); } return s; }
`;
/** Lit materials get wet, icy and snowed on through this. Works on Standard/Physical; Lambert and Phong get the colour part. */
export function applyEnv<T extends THREE.Material>(m: T, ctx: Ctx, o: EnvShading = {}): T {
  const { wet = 1, snow = 1, puddles = 0 } = o;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, ctx.env.uniforms, { uWetK: { value: wet }, uSnowK: { value: snow } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vEnvN;\nvarying vec3 vEnvP;')
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
        { vec3 n_=objectNormal;
        #ifdef USE_INSTANCING
          n_=mat3(instanceMatrix)*n_;
        #endif
        vEnvN=normalize(mat3(modelMatrix)*n_); }`)
      .replace('#include <project_vertex>', `#include <project_vertex>
        { vec4 p_=vec4(transformed,1.);
        #ifdef USE_INSTANCING
          p_=instanceMatrix*p_;
        #endif
        vEnvP=(modelMatrix*p_).xyz; }`);
    const look = (gloss: boolean) => `
        float ePud_=0.; { float up_=clamp(normalize(vEnvN).y,0.,1.), w_=uWet*uWetK*(.45+.55*up_);
          ${puddles ? `if(up_>.95){ float n_=envN(vEnvP.xz*.23)*.55+envN(vEnvP.xz*.71+9.)*.3+envN(vEnvP.xz*2.3)*.15; ePud_=smoothstep(.62-.09*uWet,.72-.08*uWet,n_)*smoothstep(.95,.99,up_)*smoothstep(.25,.8,uWet)*${puddles.toFixed(2)}*(1.-smoothstep(.2,.6,uSnow)); }` : ''}
          ${gloss ? `float por_=mix(.86,.5,smoothstep(.25,.9,roughnessFactor)); diffuseColor.rgb*=mix(1.,por_,w_*(1.-metalnessFactor)); roughnessFactor=mix(roughnessFactor,min(roughnessFactor,mix(.42,.24,up_)),w_*.9); roughnessFactor=mix(roughnessFactor,.045,ePud_); diffuseColor.rgb*=1.-.35*ePud_;` : 'diffuseColor.rgb*=mix(1.,.6,w_);'}
          if(uSnow*uSnowK>.01){ float n_=envN(vEnvP.xz*.6)*.6+envN(vEnvP.xz*2.9)*.4, s_=clamp(uSnow*1.75-n_*.75,0.,1.)*uSnowK*smoothstep(.42+.2*n_,.7+.15*n_,up_); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.84,.90),s_); ${gloss ? 'roughnessFactor=mix(roughnessFactor,.8,s_); metalnessFactor*=1.-s_;' : ''} } }`;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vEnvN;\nvarying vec3 vEnvP;\nuniform float uTime,uWet,uNight,uSnow,uWetK,uSnowK;
        float envH(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
        float envN(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(envH(i),envH(i+vec2(1,0)),f.x),mix(envH(i+vec2(0,1)),envH(i+vec2(1,1)),f.x),f.y); }${puddles ? `\nuniform float uRainNow;${RAIN_RINGS}` : ''}`)
      .replace('#include <specularmap_fragment>', '#include <specularmap_fragment>' + look(false))
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>' + look(true));
    if (puddles) { s.uniforms.uRainNow = (ctx.env as any).rainNow ?? { value: 0 }; s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        if(ePud_>.01){ vec2 r_=uRainNow>.03&&distance(cameraPosition,vEnvP)<28.?envRings(vEnvP.xz,uTime)*uRainNow*.4:vec2(0.); normal=normalize(mix(normal,normalize((viewMatrix*vec4(-r_.x,1.,-r_.y,0.)).xyz),ePud_)); }`); }
    o.patch?.(s);
  };
  m.customProgramCacheKey = () => `env|${o.key ?? ''}|${puddles}|${o.patch ? o.patch.toString().length : 0}`;
  return m;
}
