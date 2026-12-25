/**
 * Aerial perspective, low cloud on the hillsides and moving cloud shadows for EVERY material in the game.
 * It works by replacing three's fog, tone mapping and light shader chunks before the first material compiles. All values live in
 * one Float32Array: three passes typed arrays by reference when it clones uniforms, so each material sees the same memory.
 */
import * as THREE from 'three';

/** vec4 slots: 0 sun dir, on | 1 horizon rgb, extinction | 2 sun-side horizon rgb, haze height | 3 cloud base, softness, density, raggedness
 *  4 low cloud rgb, time | 5 shadow offset xz, cover, strength | 6 zenith rgb, - | 7 ground fog density, height, -, - */
export const ATM = new Float32Array(32);
export const atmUniform = { uAtm: { value: ATM } };

export const ATM_GLSL = /* glsl */`
#ifndef ATM_PARS
#define ATM_PARS
uniform vec4 uAtm[8];
float atmH(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float atmN(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(atmH(i),atmH(i+vec2(1,0)),f.x),mix(atmH(i+vec2(0,1)),atmH(i+vec2(1,1)),f.x),f.y); }
/** Colour of far haze in a direction: horizon tint plus the glow around the sun. */
vec3 atmHaze(vec3 d){ float g=max(dot(d,uAtm[0].xyz),0.); g=g*g; return mix(uAtm[1].rgb,uAtm[2].rgb,clamp(g*g*.75+pow(g,14.)*.25,0.,1.)); }
float atmExpAvg(float y0,float y1,float h){ float a=max(y0,0.)/h,b=max(y1,0.)/h,d=b-a; return abs(d)<.002?exp(-a):(exp(-a)-exp(-b))/d; }
/** Optical depth of the cloud layer that hangs on the hills, from the camera along v. */
float atmCloudOD(vec3 cam,vec3 v,float len){
  vec4 c=uAtm[3]; if(c.z<=0.) return 0.; vec3 wp=cam+v; if(max(cam.y,wp.y)<c.x-c.w) return 0.;
  vec2 q=(wp.xz-uAtm[5].xy*.35); float n=atmN(q*.0021)*.6+atmN(q*.0067+7.)*.3+atmN(q*.021)*.1; float b=c.x+(n-.5)*2.*c.w;
  vec2 t=max((vec2(cam.y,wp.y)-b)/c.y,0.); vec2 F=mix(t*t*.5,t-.5,step(1.,t)); float dy=(wp.y-cam.y)/c.y;
  float m=abs(dy)<.01?clamp(t.x,0.,1.):abs(F.y-F.x)/abs(dy); return m*c.z*len;
}
vec3 atmFog(vec3 col,vec3 v){
  if(uAtm[0].w<.5) return col;
  float len=length(v); vec3 d=v/max(len,1e-3); float y1=cameraPosition.y+v.y;
  float od=len*(uAtm[1].w*atmExpAvg(cameraPosition.y,y1,uAtm[2].w)+uAtm[7].x*atmExpAvg(cameraPosition.y,y1,uAtm[7].y));
  col=mix(atmHaze(d),col,exp(-od*vec3(.8,.97,1.22)));
  float c=atmCloudOD(cameraPosition,v,len); return mix(uAtm[4].rgb,col,exp(-c));
}
/** 1 in the sun, less under a passing cloud. */
float atmCloudShadow(vec3 wp){
  if(uAtm[5].w<.01) return 1.; vec2 q=(wp.xz+uAtm[0].xz/max(uAtm[0].y,.15)*(900.-wp.y)*.25-uAtm[5].xy)*.0011; float n=atmN(q)*.62+atmN(q*2.7+3.)*.38;
  return 1.-uAtm[5].w*smoothstep(uAtm[5].z-.09,uAtm[5].z+.09,n);
}
#endif
`;

export function installAtmosphere() {
  const C = THREE.ShaderChunk as Record<string, string>;
  C.fog_pars_vertex = '#ifdef USE_FOG\nvarying float vFogDepth;\nvarying vec3 vFogPos;\n#endif\n';
  C.fog_vertex = '#ifdef USE_FOG\nvFogDepth=-mvPosition.z; vFogPos=transpose(mat3(viewMatrix))*mvPosition.xyz;\n#endif\n';
  C.fog_pars_fragment = `#ifdef USE_FOG\nuniform vec3 fogColor;\nvarying float vFogDepth;\nvarying vec3 vFogPos;\n#ifdef FOG_EXP2\nuniform float fogDensity;\n#else\nuniform float fogNear;\nuniform float fogFar;\n#endif\n${ATM_GLSL}\n#endif\n`;
  // Fog must happen in linear light, so it runs just before tone mapping; materials without that chunk get it at the usual place.
  C.tonemapping_fragment = `#if defined(USE_FOG) && !defined(ATM_DONE)\n#define ATM_DONE\ngl_FragColor.rgb=atmFog(gl_FragColor.rgb,vFogPos);\n#endif\n${C.tonemapping_fragment}`;
  C.fog_fragment = '#if defined(USE_FOG) && !defined(ATM_DONE)\n#define ATM_DONE\ngl_FragColor.rgb=atmFog(gl_FragColor.rgb,vFogPos);\n#endif\n';
  C.lights_pars_begin = ATM_GLSL + C.lights_pars_begin;
  C.lights_fragment_begin = C.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', `getDirectionalLightInfo( directionalLight, directLight );
		#if UNROLLED_LOOP_INDEX == 0
		directLight.color*=atmCloudShadow(cameraPosition+transpose(mat3(viewMatrix))*geometryPosition);
		#endif`);
  for (const k of Object.keys(THREE.ShaderLib)) Object.assign((THREE.ShaderLib as any)[k].uniforms, atmUniform);
  Object.assign(THREE.UniformsLib.fog, atmUniform); Object.assign(THREE.UniformsLib.lights, atmUniform);
}

const smooth = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export { smooth as smoothstep };
