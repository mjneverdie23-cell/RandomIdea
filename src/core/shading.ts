/** Shared weather response for lit materials: wet darkening + gloss, snow on upward faces, night windows. Owner: env. */
import type * as THREE from 'three';
import type { Ctx } from './types.ts';
export interface EnvShading { /** 0..1 how much rain affects it */ wet?: number; /** 0..1 how much snow sticks */ snow?: number; key?: string; /** extra patch run after this one */ patch?: (s: THREE.WebGLProgramParametersWithUniforms) => void }
export function applyEnv<T extends THREE.Material>(m: T, ctx: Ctx, o: EnvShading = {}): T {
  const { wet = 1, snow = 1 } = o;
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
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vEnvN;\nvarying vec3 vEnvP;\nuniform float uTime,uWet,uNight,uSnow,uWetK,uSnowK;')
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
        { float up_=clamp(vEnvN.y,0.,1.), w_=uWet*uWetK*(.45+.55*up_); diffuseColor.rgb*=mix(1.,.62,w_); roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.22),w_*.85);
          float s_=smoothstep(.45,.8,up_)*uSnow*uSnowK; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.89,.94),s_); roughnessFactor=mix(roughnessFactor,.85,s_); }`);
    o.patch?.(s);
  };
  m.customProgramCacheKey = () => `env|${o.key ?? ''}|${o.patch ? o.patch.toString().length : 0}`;
  return m;
}
