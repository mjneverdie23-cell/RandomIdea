/** One material for every wall, roof, window and sign: two texture arrays plus a sign atlas, window grid computed per pixel. */
import * as THREE from 'three';
import type { Ctx } from '../core/types.ts';
import { fetchAsset } from '../core/assets.ts';
import { applyEnv } from '../core/shading.ts';
import { ROUGH, TILE, WIN } from './config.ts';

async function pixels(path: string): Promise<{ d: Uint8ClampedArray; w: number; h: number }> {
  const bmp = await createImageBitmap(new Blob([await fetchAsset(path)], { type: 'image/webp' }), { colorSpaceConversion: 'none' }), c = document.createElement('canvas'); c.width = bmp.width; c.height = bmp.height; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(bmp, 0, 0); return { d: g.getImageData(0, 0, c.width, c.height).data, w: c.width, h: c.height };
}
/** Strip image (colour + separate alpha) -> texture array; small = half resolution for weak machines. */
async function array(name: string, small: boolean, aniso: number, repeat: boolean): Promise<THREE.DataArrayTexture> {
  const [c, a] = await Promise.all([pixels(`textures/city/${name}.webp`), pixels(`textures/city/${name}a.webp`)]), n = c.h / c.w; let s = c.w, d = new Uint8Array(c.d.buffer); for (let i = 0; i < a.d.length; i += 4) d[i + 3] = a.d[i];
  if (small) { const h = s / 2, o = new Uint8Array(h * h * n * 4); for (let y = 0; y < h * n; y++) for (let x = 0; x < h; x++) for (let k = 0; k < 4; k++) { const i = (y * 2 * s + x * 2) * 4 + k; o[(y * h + x) * 4 + k] = d[i] + d[i + 4] + d[i + s * 4] + d[i + s * 4 + 4] >> 2; } d = o; s = h; }
  const t = new THREE.DataArrayTexture(d, s, s, n); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
const f = (v: number) => v.toFixed(3);
const VERT = /* glsl */`
attribute vec3 aUv; attribute vec4 aCol,aA,aB; varying vec3 vCu; flat varying vec4 vCc,vCa,vCb;`;
const FRAG = /* glsl */`
precision highp sampler2DArray;
uniform sampler2DArray uWalls,uWins; uniform sampler2D uSigns; uniform vec3 uSkyColor,uSunColor; varying vec3 vCu; flat varying vec4 vCc,vCa,vCb;
const float TILE[16]=float[16](${TILE.map(f)}); const float ROUGH[16]=float[16](${ROUGH.map(f)});
const vec4 WIN[16]=vec4[16](${WIN.map(w => `vec4(${w.map(f)})`)});
float hs(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
vec3 room(vec2 p,vec3 V,float H,float w,float h){                       // cheap interior: one box behind the glass
  vec3 r=-V, a=vec3(((r.x>0.?w:-w)-p.x)/r.x,((r.y>0.?H:0.)-p.y)/r.y,-3.6/r.z); float t=min(a.x,min(a.y,a.z)); vec3 q=vec3(p,0.)+r*t;
  vec3 wc=mix(vec3(.72,.62,.48),mix(vec3(.45,.55,.58),vec3(.78,.74,.68),fract(h*7.)),fract(h*13.)), c=t==a.y?(r.y>0.?vec3(.85):vec3(.30,.20,.13)):wc;
  if(t==a.z){ float k=step(.55,fract(h*31.)); vec2 g=abs(q.xy-vec2((fract(h*17.)-.5)*w,1.5)); c=mix(c,vec3(.25+.4*fract(h*3.),.22,.2),k*step(g.x,.55)*step(g.y,.38)); if(q.y<.85) c*=.45; }
  vec3 L=vec3(0.,H-.4,-1.8)-q; return c*(.25+1.1/(1.+dot(L,L)*.55)); }
vec3 shopTint(float h){ int i=int(h*7.); return i==0?vec3(.02,.05,.035):i==1?vec3(.12,.015,.015):i==2?vec3(.02,.03,.06):i==3?vec3(.6,.57,.5):i==4?vec3(.05,.05,.05):i==5?vec3(.16,.09,.04):vec3(.03,.09,.09); }`;
const MAIN = /* glsl */`
vec3 cN; float cR; vec3 cE=vec3(0.);
{
  vec3 N=normalize(vEnvN), T=abs(N.y)>.995?vec3(1.,0.,0.):normalize(cross(vec3(0.,1.,0.),N)), B=cross(N,T), eye=cameraPosition-vEnvP; float dist=length(eye); vec3 V=eye/dist, Vt=vec3(dot(V,T),dot(V,B),max(dot(V,N),.06));
  int a=int(vCa.x+.5), kind=a/16, L=a-kind*16, wl=int(vCa.y+.5), gf=int(vCa.z+.5); float seed=vCa.w, cw=vCb.x/32., fh=vCb.y/50., n=vCb.z, nf=vCb.w, gh=vCc.a*6.375; vec3 col=vCc.rgb;
  vec2 m=kind==0?vec2(vCu.x*cw,vCu.y):kind==1?vCu.xy:vec2(vCu.x*vCu.z,vCu.y); vec2 dx=dFdx(m), dy=dFdy(m), px=max(abs(dx)+abs(dy),1e-5); float ao=1.;
  int L0=L; float g=vCu.z, v=vCu.y, top=gh+(nf-1.)*fh; bool shop=false; float ends=9.;
  if(kind==0){
    if((gf&8)!=0&&(v<g+.35||v<.02)){ L=(gf&64)!=0?6:2; col=(gf&64)!=0?vec3(.42,.41,.39):mix(vec3(.55,.54,.52),col,.35); }
    ends=n>0.?min(vCu.x,n-vCu.x)*cw+.45:9.; ao=mix(.72,1.,smoothstep(-.1,1.3,v-g)); if((gf&32)==0&&nf>0.) ao*=mix(.62,1.,smoothstep(0.,.75,abs(top-v)+(v>top?1.:0.)));
  }
  vec4 tx=textureGrad(uWalls,vec3(m/TILE[L],float(L)),dx/TILE[L],dy/TILE[L]); float mac=textureGrad(uWalls,vec3(m*.031+seed*.13,10.),dx*.031,dy*.031).r*2.;
  vec3 alb=mix(vec3(.40,.385,.36),col,tx.a)*tx.r*2.*mix(1.,mac,kind==1&&L>7?.9:.45); cR=ROUGH[L]; vec2 nn=(tx.gb-.5)*2.;
  if(kind==0){
    if((gf&16)!=0&&L==L0){ float tr=max(clamp((.15-ends)/px.x+.5,0.,1.),(gf&32)==0?clamp((v-top+.2)/px.y+.5,0.,1.):0.); alb=mix(alb,vec3(.78,.77,.74),tr); nn*=1.-tr; }
    if((gf&128)!=0){ float bd=clamp((.17-abs(v-gh+.12))/px.y+.5,0.,1.)*step(.5,nf-1.); if((gf&32)==0) bd=max(bd,clamp((v-top+.38)/px.y+.5,0.,1.)*step(v,top+.1)); alb=mix(alb,min(col*1.12+.03,vec3(.85)),bd*.8); nn*=1.-bd; ao*=1.-.35*smoothstep(.3,.0,abs(v-gh+.42))*step(v,gh-.28)*step(.5,nf-1.); }
  }
  float cov=0.; vec2 p=vec2(0.), wh=vec2(1.), wc=vec2(0.); vec3 tint=col; float H=3., hw=1., id=0.; vec4 W=vec4(0.);
  if(kind==0&&n>0.&&nf>0.){
    float fl,fy; if(v<0.){ fl=-1.-floor(-v/fh); fy=v-(fl+1.)*fh+fh; H=fh; fy=mod(v,fh); } else if(v<gh){ fl=0.; fy=v; H=gh; } else { fl=1.+floor((v-gh)/fh); fy=mod(v-gh,fh); H=fh; }
    shop=(gf&7)==1&&fl==0.; float bay=shop?2.:1., c=floor(vCu.x/bay); hw=cw*bay*.5; p=vec2((vCu.x/bay-c-.5)*cw*bay,fy); id=hs(vec3(c+1.,fl+3.,seed+1.));
    if(shop) wl=id<.24?10:9; if(!shop&&wl==12&&mod(c,2.)>.5) wl=2; W=WIN[wl]; wh=vec2(min(W.x>90.?hw*2.:W.x,hw*2.-.24),min(W.y,H-(W.x>90.?.0:.3))); if(shop) wh=vec2(min(wl==10?2.:hw*2.-.5,6.),min(2.9,H-.55)); float sill=shop?.02:max(min(W.z,H-wh.y-.22),.0); wc=vec2(0.,sill+wh.y*.5);
    bool ok=c>=0.&&c*bay<n-.01&&fl<nf-.5&&(shop||v-fy+sill>g+(fl<0.?.45:-.55)); vec2 q=abs(p-wc), fr=vec2(wh.x/(hw*2.),wh.y/H);
    vec2 cv=mix(clamp((wh*.5-q)/px+.5,0.,1.),fr,smoothstep(.3,.9,px/vec2(hw*2.,H))); cov=ok?cv.x*cv.y:0.; if(shop) tint=shopTint(hs(vec3(seed,floor(c/3.),5.)));
    ao=mix(ao,1.,cov*.6);
  } else if(kind==2){ W=WIN[wl]; wh=vec2(vCu.z,W.w>0.?W.y*vCu.z/W.x:1.); p=(vCu.xy-.5)*vec2(vCu.z,1.); cov=1.; id=hs(vec3(floor(vEnvP.xz*.5),seed)); shop=wl==9||wl==10; hw=wh.x*.6; }
  if(cov>.002){
    float dep=kind==0?W.w:.03; vec2 s=(p-wc)/(kind==2?vec2(vCu.z,1.):wh)+.5, gx=dx/(kind==2?vec2(vCu.z,1.):wh), gy=dy/(kind==2?vec2(vCu.z,1.):wh); if(kind==2) s=vCu.xy;
    float lod=max(px.x,px.y); vec2 off=Vt.xy/Vt.z*dep*(1.-smoothstep(.05,.2,lod)); vec2 s2=s-off/wh; float rev=kind==0?step(.5,max(abs(s2.x-.5),abs(s2.y-.5))):0.; if(kind==2) s2=s;
    vec4 w=textureGrad(uWins,vec3(clamp(s2,.004,.996),float(wl)),gx,gy); if(kind==2){ if(w.a<.5) discard; w.a=1.; } cov*=mix(w.a,1.,rev);
    vec3 fc=mix(vec3(.80,.79,.76),tint,w.b)*w.r*1.18; float gl=w.g*(1.-rev); if(rev>.5) fc=alb*(s2.y>1.?.45:s2.y<0.?1.1:.75);
    // glass: curtains or blinds, room behind, sky reflection
    float night=smoothstep(.1+.4*fract(id*5.7),.3+.4*fract(id*5.7),uNight), on=step(fract(id*9.3),shop?.93:(W.x>90.||wl==5||wl==7)?.26:.5); vec2 e=abs(s2-.5)*2.; float cu=shop||wl==6||wl==14?0.:max(smoothstep(.0,.02,e.x-1.+.55*fract(id*3.1)),smoothstep(0.,.02,s2.y-1.+.6*max(0.,fract(id*4.3)-.45)));
    float near=1.-smoothstep(.05,.18,lod); vec3 in_=vec3(.42,.36,.30); if(near>0.) in_=mix(in_,room(vec2(p.x,(kind==2?1.:p.y)+(kind==2?s.y*1.5:0.)),Vt,max(H,2.4),max(hw,1.2),id)*1.15,near); in_=mix(in_,vec3(.8,.74,.64),cu*.85);
    float near2=1.-smoothstep(.12,.4,lod); if(shop&&wl==9&&near2>0.){ vec2 q=vec2(p.x,p.y)-Vt.xy/Vt.z*.5; float k=floor(q.x/.85), h1=hs(vec3(k,id*91.,2.)), h2=hs(vec3(k,id*57.,4.)), h3=fract(h2*7.3), x=abs(fract(q.x/.85)-.5)*.85;   // window dressing: dummies in clothes or stacked goods
      vec3 gc=mix(vec3(.58,.54,.48),.42+.4*cos(6.283*(h3+vec3(0.,.33,.67))),.32); float y=q.y, body=step(.62,y)*step(y,1.62)*step(x,mix(.16,.21,smoothstep(1.,1.45,y))-.13*smoothstep(1.48,1.62,y)), head=step(length(vec2(x,y-1.76)),.10), box=step(.5,y)*step(y,.72+.5*h1)*step(x,.25)*(.75+.25*step(.04,fract(y*5.+h1))); bool dummy=fract(id*37.)<.5; float it=(dummy?max(body,head):box)*step(.35,h1);
      vec3 ic=dummy?(head>.5?vec3(.72,.66,.6):y<.98?gc.zxy*.5:gc):gc*(.6+.4*fract(floor(y*5.+h1)*.37)); in_=mix(in_,ic*(.6+.4*smoothstep(.4,2.2,y)),clamp(it,0.,1.)*near2); float sh=step(y,.5); in_=mix(in_,vec3(.5,.44,.37),sh*near2); in_*=1.+.5*near2*smoothstep(2.,2.7,y); }
    vec3 warm=shop?vec3(1.,.80,.56):mix(vec3(1.,.62,.30),vec3(1.,.80,.58),fract(id*21.)), R=reflect(-V,normalize(N+T*(fract(id*2.3)-.5)*.03+B*(fract(id*8.1)-.5)*.03));
    vec3 sky=mix(uSkyColor*.30,mix(uSkyColor*1.05,uSkyColor*.75,smoothstep(.2,.9,R.y)),smoothstep(-.04,.22+.1*sin(vEnvP.x*.05+R.x*9.),R.y)); float fr=(.10+.90*pow(1.-max(Vt.z,0.),4.))*(1.-.45*smoothstep(.15,.8,lod));
    vec3 ge=in_*(uSkyColor*(shop?.16:.09)+warm*(shop?.16*(1.-uNight):0.))*w.r+sky*fr+in_*in_*warm*on*night*(shop?2.4:1.5);
    alb=mix(alb,mix(fc,vec3(.35)*cu*.35+.015,gl),cov); cE=ge*gl*cov; cR=mix(cR,mix(.55,.07,gl),cov); nn*=1.-cov;
  }
  if(kind==3){ vec4 s=texture2D(uSigns,vCu.xy); alb=s.rgb*.85; cR=.5; cE=s.rgb*s.rgb*uNight*1.6; nn=vec2(0.); }
  diffuseColor.rgb=alb*ao*.86; cN=normalize(N+(T*nn.x+B*nn.y)*(1.-smoothstep(60.,220.,dist)));
}`;
export async function cityMaterial(ctx: Ctx, signs: THREE.Texture): Promise<THREE.MeshStandardMaterial> {
  const low = ctx.settings.quality === 'low', an = low ? 2 : 8, [w, i] = await Promise.all([array('walls', low, an, true), array('windows', low, an, false)]);
  const m = new THREE.MeshStandardMaterial({ roughness: .8, metalness: 0 });
  return applyEnv(m, ctx, { key: 'city', wet: .8, patch: s => {
    Object.assign(s.uniforms, { uWalls: { value: w }, uWins: { value: i }, uSigns: { value: signs } });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT).replace('#include <begin_vertex>', '#include <begin_vertex>\nvCu=vec3(aUv.xy/(aA.x>31.5?16384.:64.),aUv.z/64.); vCc=vec4(pow(aCol.rgb,vec3(2.2)),aCol.a); vCa=aA; vCb=aB;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG).replace('#include <map_fragment>', MAIN).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=cR;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize((viewMatrix*vec4(cN,0.)).xyz);').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=cE;');
  } });
}
