/** Terrain shader: baked colour plus tiling detail, kerbs, puddles, snow, lamp light, rock on steep slopes; cut out along the shoreline and at tunnel mouths. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { HALF } from '../core/world.ts';
import { NOISE_GLSL, PAD } from './bake.ts';
import { REPEAT, type Detail, type Maps } from './textures.ts';

export interface TileUniforms { uT1: { value: THREE.Texture | null }; uT2: { value: THREE.Texture | null }; /** x0, z0, 1/size of the baked square, 0 none / 1 colour / 2 colour + material */ uRect: { value: THREE.Vector4 } }
export interface SharedUniforms { [k: string]: THREE.IUniform }
export function sharedUniforms(ctx: Ctx, d: Detail, m: Maps, detailDist: number): SharedUniforms {
  return { ...ctx.env.uniforms, uAlb: { value: d.albedo }, uRel: { value: d.relief }, uShore: { value: m.sdf }, uFar: { value: m.far }, uRep: { value: REPEAT.map(v => 1 / v) }, uMean: { value: d.mean.map(c => new THREE.Vector3(...c)) }, uDet: { value: detailDist } };
}
/** Colour of street light on the ground (warm white LED / sodium mix). */
export const LAMP_GLSL = 'const vec3 LAMP=vec3(1.,.72,.42);';
export const DETAIL_GLSL = `uniform sampler2DArray uAlb,uRel; uniform float uRep[16]; uniform vec3 uMean[16];`;

const FRAG_HEAD = `
varying vec3 vW; varying vec3 vWN;
uniform highp sampler2D uT1,uT2,uShore,uFar; uniform highp sampler2DArray uAlb,uRel; uniform vec4 uRect; uniform float uRep[16]; uniform vec3 uMean[16]; uniform float uDet,uTime,uWet,uNight,uSnow; uniform vec3 uSkyColor;
${LAMP_GLSL}
${NOISE_GLSL}
float gRough,gLamp,gPud; vec3 gN;
struct Mat { vec3 k; vec2 n; float h; };
Mat layer(int l,vec2 p,vec2 dx,vec2 dy,float mixv){
  float r=uRep[l]; vec4 a=textureGrad(uAlb,vec3(p*r,float(l)),dx*r,dy*r); vec2 n=textureGrad(uRel,vec3(p*r,float(l)),dx*r,dy*r).rg*2.-1.;
  bool grid=l==1||l==2||l==10||l==12||l==13;
  if(!grid){ float q=r*.37; vec2 pr=vec2(p.x*.8-p.y*.6,p.x*.6+p.y*.8); vec2 ax=vec2(dx.x*.8-dx.y*.6,dx.x*.6+dx.y*.8)*q,ay=vec2(dy.x*.8-dy.y*.6,dy.x*.6+dy.y*.8)*q; vec4 b=textureGrad(uAlb,vec3(pr*q,float(l)),ax,ay); a=mix(a,b,mixv*.7); n*=1.-mixv*.5; }
  return Mat(a.rgb/max(uMean[l],vec3(.004)),vec2(n.x,-n.y),a.a);
}
float layRough(int l){ return l==0?.86:l==15?.88:l==1?.72:l==2?.78:l==10?.75:l==7?.8:.94; }
`;
const FRAG_COLOR = `
{
  float dist=length(vViewPosition); vec3 N=normalize(vWN); vec2 P=vW.xz,dx=dFdx(P),dy=dFdy(P); float slope=1.-N.y;
  vec3 col=texture2D(uFar,(P+${HALF.toFixed(1)})/${(2 * HALF).toFixed(1)}).rgb; float lamp=0.,pud=-1.,rough=.92; vec2 dn=vec2(0.); float hgt=.5,nat=1.,kerbN=0.; vec2 kg=vec2(0.);
  float big=noise(P*.31),mid=noise(P*1.7);
  if(uRect.w>.5){
    vec2 uv=(P-uRect.xy)*uRect.z; vec4 t=texture2D(uT1,uv); col=t.rgb; lamp=t.a;
    float sat=max(col.r,max(col.g,col.b))-min(col.r,min(col.g,col.b)); nat=smoothstep(.22,.4,sat/max(max(col.r,max(col.g,col.b)),.01)); pud=mix(.35,-1.,nat);
    #ifdef DET
    if(uRect.w>1.5&&dist<uDet){
      ivec2 S=textureSize(uT2,0); vec2 q=uv*vec2(S)-.5; ivec2 i=ivec2(floor(q)); vec2 f=q-vec2(i); ivec2 mx=S-1;
      vec4 a=texelFetch(uT2,clamp(i,ivec2(0),mx),0),b=texelFetch(uT2,clamp(i+ivec2(1,0),ivec2(0),mx),0),c=texelFetch(uT2,clamp(i+ivec2(0,1),ivec2(0),mx),0),d=texelFetch(uT2,clamp(i+ivec2(1,1),ivec2(0),mx),0);
      vec4 w=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y); vec4 L=floor(vec4(a.r,b.r,c.r,d.r)*255./8.); vec4 av=a*w.x+b*w.y+c*w.z+d*w.w;
      float l0=w.x>=w.y&&w.x>=w.z&&w.x>=w.w?L.x:w.y>=w.z&&w.y>=w.w?L.y:w.z>=w.w?L.z:L.w; float w0=dot(w,vec4(equal(L,vec4(l0)))); float l1=L.x!=l0?L.x:L.y!=l0?L.y:L.z!=l0?L.z:L.w;
      float fade=1.-smoothstep(uDet*.45,uDet,dist),mv=smoothstep(.35,.65,big*.6+mid*.4); Mat A=layer(int(l0),P,dx,dy,mv);
      if(w0<.98&&dist<60.){ Mat B=layer(int(l1),P,dx,dy,mv); float t2=clamp((1.-w0+(B.h-A.h)*.35-.5)*6.+.5,0.,1.); A.k=mix(A.k,B.k,t2); A.n=mix(A.n,B.n,t2); A.h=mix(A.h,B.h,t2); }
      col*=mix(vec3(1.),clamp(A.k,0.,2.6),fade); hgt=mix(.5,A.h,fade); dn=A.n*fade*1.1; rough=layRough(int(l0)); pud=mix(pud,av.a,1.); nat=(l0>3.5&&l0<9.5&&l0!=8.)?1.:0.;
      float k=(av.g-.5)*2.54; if(av.b>.3&&abs(k)<.4){ vec2 g=vec2(b.g+d.g-a.g-c.g,c.g+d.g-a.g-b.g); g/=max(length(g),1e-4); float px=length(dx)+length(dy); kerbN=(smoothstep(-.03-px,0.,k)-smoothstep(.03,.07+px,k))*fade; kg=-g; col*=1.-.55*smoothstep(-.12-px,-.01,k)*step(k,.0)*fade; }
    }
    #endif
  }
  // bare rock where it is too steep for soil
  float rk=smoothstep(.2,.34,slope+(big-.5)*.14+(mid-.5)*.05)*max(nat,smoothstep(.3,.45,slope));
  if(rk>.01){ vec3 bl=pow(abs(N),vec3(3.)); bl/=bl.x+bl.y+bl.z; float r=uRep[7]; vec3 rc=vec3(0.); vec3 Pr=vW*r,Dx=dFdx(Pr),Dy=dFdy(Pr); vec2 rn=vec2(0.);
    if(bl.y>.1){ rc+=bl.y*textureGrad(uAlb,vec3(Pr.xz,7.),Dx.xz,Dy.xz).rgb; } if(bl.x>.05){ rc+=bl.x*textureGrad(uAlb,vec3(Pr.zy,7.),Dx.zy,Dy.zy).rgb; } if(bl.z>.05){ rc+=bl.z*textureGrad(uAlb,vec3(Pr.xy,7.),Dx.xy,Dy.xy).rgb; }
    rn=textureGrad(uRel,vec3(Pr.zx*.9,7.),Dx.zx*.9,Dy.zx*.9).rg*2.-1.; rc/=max(bl.x*step(.05,bl.x)+bl.y*step(.1,bl.y)+bl.z*step(.05,bl.z),.1); rc*=.7+.5*noise(P*.09+vW.y*.2); rc=mix(rc,vec3(.05,.075,.02),smoothstep(.55,.8,noise(P*.6+vW.y)*.6+N.y*.35)*.8);
    col=mix(col,rc,rk); dn=mix(dn,rn*1.3,rk); rough=mix(rough,.82,rk); pud*=1.-rk; nat=max(nat,rk); }
  // rain: darken, gloss, puddles in ruts, gutters and joints
  float hard=1.-nat,flatK=smoothstep(.035,.006,slope); float pn=noise(P*.23+40.)*.55+noise(P*.71+11.)*.3+mid*.15; float thr=1.02-clamp(pud,0.,1.)*.62-uWet*.22;
  float pd=pud<.02?0.:smoothstep(thr,thr+.07,pn+(.5-hgt)*.16)*flatK*smoothstep(.3,.7,uWet)*smoothstep(260.,90.,dist);
  col*=mix(1.,mix(.72,.5,hard),uWet); rough=mix(rough,mix(.8,.34+.25*hgt,hard),uWet); dn*=mix(1.,.7,uWet*hard);
  col*=1.-.55*pd; rough=mix(rough,.045,pd); dn*=1.-pd;
  if(pd>.01&&dist<40.){ vec2 c=floor(P*3.),q=fract(P*3.)-.5; float ph=fract(uTime*1.4+hash(c)*7.),rr=length(q)-ph*.45; dn+=q/max(length(q),.05)*sin(rr*50.)*smoothstep(.07,.0,abs(rr))*(1.-ph)*.22*pd*step(.6,uWet); }
  float sn=uSnow*smoothstep(.45,.2,slope)*smoothstep(-.1,.5,uSnow*1.3-mid*.25-big*.2-(hard>.5?.32+.25*big:0.)); col=mix(col,vec3(.8,.84,.9)*(.92+.08*mid),sn); rough=mix(rough,.8,sn); dn*=1.-.8*sn; pd*=1.-sn;
  gN=normalize(N+vec3(dn.x,0.,dn.y)+vec3(kg.x,0.,kg.y)*kerbN*1.1*(1.-sn)); gRough=rough; gLamp=lamp; gPud=pd; diffuseColor.rgb=col;
}`;

export function terrainMaterial(shared: SharedUniforms, det: boolean): THREE.MeshStandardMaterial & { tile: TileUniforms } {
  const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }) as THREE.MeshStandardMaterial & { tile: TileUniforms };
  const tile: TileUniforms = { uT1: { value: null }, uT2: { value: null }, uRect: { value: new THREE.Vector4() } }; m.tile = tile; if (det) m.defines = { ...m.defines, DET: 1 };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, shared, tile);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec3 vWN;').replace('#include <project_vertex>', '#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz; vWN=objectNormal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + FRAG_HEAD)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\nif(texture2D(uShore,(vW.xz+${HALF.toFixed(1)})/${(2 * HALF).toFixed(1)}).r<.5005) discard;`)
      .replace('#include <map_fragment>', FRAG_COLOR).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize((viewMatrix*vec4(gN,0.)).xyz);')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        reflectedLight.indirectDiffuse+=diffuseColor.rgb*LAMP*gLamp*uNight*1.15;
        #ifndef USE_ENVMAP
        { vec3 V=normalize(vViewPosition); float fr=pow(1.-clamp(dot(normal,V),0.,1.),5.); reflectedLight.indirectSpecular+=uSkyColor*(.02+.98*fr)*pow(1.-gRough,2.)*.9; }
        #endif`);
  };
  m.customProgramCacheKey = () => 'terrain' + (det ? 1 : 0); return m;
}
export { PAD };
