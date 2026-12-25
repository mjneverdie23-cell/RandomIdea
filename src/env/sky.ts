/** Sun and moon path, sky colours, the sky dome (clouds, stars, moon) and the ambient light baked from it. */
import * as THREE from 'three';
import { ATM, ATM_GLSL, atmUniform, smoothstep } from './atmosphere.ts';
import type { Look } from './weather.ts';

const LAT = 60.4 * Math.PI / 180, DEC = 12 * Math.PI / 180, NOON = 13.3;      // a late August day: sunrise about 06, sunset about 20:45
export function sunDirection(hour: number, dec = DEC, out = new THREE.Vector3()) {
  const H = (hour - NOON) * Math.PI / 12, n = Math.cos(LAT) * Math.sin(dec) - Math.sin(LAT) * Math.cos(dec) * Math.cos(H);
  return out.set(-Math.cos(dec) * Math.sin(H), Math.sin(LAT) * Math.sin(dec) + Math.cos(LAT) * Math.cos(dec) * Math.cos(H), -n).normalize();
}
type V3 = [number, number, number];
/** sun elevation in degrees, zenith, horizon, horizon towards the sun, light colour, light strength */
const PAL: [number, V3, V3, V3, V3, number][] = [
  [-16, [.0035, .0062, .0165], [.0125, .0175, .032], [.0135, .018, .033], [1, .4, .2], 0],
  [-9, [.005, .0105, .034], [.024, .034, .068], [.06, .046, .068], [1, .36, .16], 0],
  [-4, [.016, .034, .1], [.075, .088, .16], [.34, .17, .13], [1, .36, .16], 0],
  [-.5, [.038, .078, .2], [.18, .19, .29], [.95, .4, .19], [1, .36, .14], .12],
  [3, [.06, .12, .29], [.31, .33, .43], [1.25, .64, .31], [1, .5, .22], 1.5],
  [8, [.078, .165, .38], [.42, .5, .61], [1.15, .82, .53], [1, .67, .4], 2.5],
  [18, [.085, .2, .47], [.46, .61, .77], [.95, .87, .76], [1, .83, .64], 3.2],
  [45, [.085, .215, .53], [.46, .65, .86], [.72, .8, .9], [1, .93, .83], 3.6],
];
const mix = (a: number, b: number, t: number) => a + (b - a) * t, lum = (c: THREE.Color) => c.r * .25 + c.g * .65 + c.b * .1;

const SKY_FRAG = /* glsl */`
precision highp float; varying vec3 vDir; uniform sampler2D uNoise; uniform float uCover,uGrey,uStars,uEnv,uFlash; uniform vec3 uCloudLit,uCloudDark,uSunCol,uGround,uMoonDir; uniform vec2 uDrift;
#define cameraPosition uCam
uniform vec3 uCam;
${ATM_GLSL}
float fbm(vec2 p){ vec4 a=texture2D(uNoise,p),b=texture2D(uNoise,p*2.17+.31),c=texture2D(uNoise,p*5.3+.7); return (a.r*.62+b.r*.26+c.r*.12); }
/** Cumulus cover at a point of the cloud deck, 0..1. */
float cloudD(vec2 p){ float big=texture2D(uNoise,p*.19+.1).g, n=fbm(p)+(big-.5)*.75; float th=mix(.86,.2,uCover); return smoothstep(th,th+.2,n); }
void main(){
  vec3 d=normalize(vDir), s=uAtm[0].xyz; float y=max(d.y,0.);
  vec3 haze=atmHaze(d); float k=pow(1.-y,3.2)*.72+exp(-y*9.)*.28; vec3 col=mix(uAtm[6].rgb,haze,k);
  float sd=max(dot(d,s),0.); col+=uSunCol*(pow(sd,350.)*.5+pow(sd,40.)*.09)*(1.-uGrey);
  if(uStars>.01&&uEnv<.5){
    vec3 a=abs(d); vec2 p=a.y>a.x&&a.y>a.z?d.xz/d.y:a.x>a.z?d.yz/d.x+9.:d.xy/d.z+19.; vec2 g=p*95.,i=floor(g); float h=atmH(i); vec2 o=vec2(atmH(i+3.1),atmH(i+8.7))*.6+.2; float r=length(g-i-o);
    float tw=.75+.25*sin(uAtm[4].w*3.+h*90.); col+=step(.94,h)*smoothstep(.16,.02,r)*(.12+pow(fract(h*77.),6.)*1.3)*tw*uStars*smoothstep(.02,.25,d.y)*mix(vec3(1.,.85,.7),vec3(.75,.86,1.),fract(h*31.));
  }
  float md=dot(d,uMoonDir); if(uMoonDir.y>-.05&&uStars>.01){
    vec3 mx=normalize(cross(vec3(0,1,0),uMoonDir)),my=cross(uMoonDir,mx); vec2 q=vec2(dot(d,mx),dot(d,my))/.0125; float r=length(q);
    if(md>.9&&r<1.25){ float mar=texture2D(uNoise,q*.11+.4).a; float lit=smoothstep(-.12,.2,q.x*.55+sqrt(max(0.,1.-r*r))*.83); col=mix(col,vec3(.95,.93,.86)*(1.15-.75*smoothstep(.45,.62,mar))*mix(.03,1.35,lit),smoothstep(1.04,.96,r)*uStars); }
    col+=vec3(.20,.24,.32)*(pow(max(md,0.),900.)*.35+pow(max(md,0.),60.)*.05)*uStars;
  }
  float cov=0.;
  if(d.y>-.02){
    vec2 p=d.xz/(y+.09)*.115+uDrift; vec2 toS=normalize(s.xz+1e-4)*.02/(max(s.y,0.)+.45);
    vec2 wq=(texture2D(uNoise,p*1.3+.2).ga-.5)*.05; p+=wq; float c=cloudD(p); cov=c;
    float o1=cloudD(p+toS), o2=cloudD(p+toS*2.6), od=c*.55+o1*.9+o2*.6, li=exp(-od*1.25);
    float body=texture2D(uNoise,p*1.9+.6).r; vec3 cum=mix(uCloudDark,uCloudLit,clamp(li*1.35+.22*(body-.4),0.,1.)); cum+=uSunCol*pow(sd,8.)*exp(-od*2.2)*.9*(1.-uGrey);
    // closed deck: long soft rolls, darker bellies, brighter thin spots
    vec2 q=d.xz/(y+.16)*.055+uDrift*.5; float r1=texture2D(uNoise,q*vec2(1.,1.7)).g,r2=texture2D(uNoise,q*2.7+.3).r,r3=texture2D(uNoise,q*6.1).r; float roll=clamp((r1-.5)*1.25+(r2-.45)*.62+(r3-.45)*.2+.5,0.,1.); vec3 deck=mix(uCloudDark,uCloudLit,smoothstep(.12,.95,roll));
    vec3 cc=mix(cum,deck,uGrey); cov=mix(c,1.,smoothstep(.45,.9,uGrey));
    float ci=smoothstep(.5,.85,texture2D(uNoise,(p-wq)*vec2(.16,.5)+.2).a+texture2D(uNoise,p*vec2(.7,2.1)+.4).a*.35-.2)*.38*(1.-uGrey)*smoothstep(.04,.3,d.y); col=mix(col,uCloudLit*.92,ci*(1.-c));
    float far=1.-exp(-y*9.-.05); cc=mix(haze,cc,far); col=mix(col,cc,cov*smoothstep(-.02,.03,d.y));
  }
  if(uEnv<.5){ float e=acos(clamp(md<.9?dot(d,s):dot(d,s),-1.,1.)); col+=uSunCol*22.*smoothstep(.0072,.0058,e)*(1.-cov)*(1.-uGrey); }
  col+=vec3(.75,.8,1.)*uFlash*(.25+.75*cov);
  if(d.y<0.) col=uEnv>.5?mix(haze,uGround,smoothstep(0.,-.12,d.y)):haze;
  if(uEnv<.5){ vec3 v=d*9000.; float o=9000.*uAtm[7].x*atmExpAvg(uCam.y,uCam.y+v.y,uAtm[7].y); col=mix(haze,col,exp(-o)); float inC=smoothstep(uAtm[3].x-uAtm[3].w*.5,uAtm[3].x+uAtm[3].y,uCam.y)*step(1e-5,uAtm[3].z); col=mix(col,uAtm[4].rgb,(1.-exp(-atmCloudOD(uCam,v,9000.)))*max(inC,smoothstep(.42,.03,d.y)*(.12+.5*uGrey))*smoothstep(-.05,.02,d.y)); }
  gl_FragColor=vec4(max(col,0.),1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export class Sky {
  sunDir = new THREE.Vector3(); moonDir = new THREE.Vector3(); lightDir = new THREE.Vector3(); elev = 0; night = 0; day = 1;
  zenith = new THREE.Color(); horizon = new THREE.Color(); sunside = new THREE.Color(); light = new THREE.Color(); strength = 0; sunCol = new THREE.Color(); exposure = 1;
  mesh: THREE.Mesh; mat: THREE.ShaderMaterial; drift = new THREE.Vector2(3.1, 1.7);
  private envScene = new THREE.Scene(); private envMat: THREE.ShaderMaterial; private pmrem: THREE.PMREMGenerator; private rt: THREE.WebGLRenderTarget | null = null; private last = new Float32Array(8).fill(-9); private wait = 0;
  constructor(renderer: THREE.WebGLRenderer, noise: THREE.Texture) {
    const uniforms = { ...atmUniform, uNoise: { value: noise }, uCover: { value: .5 }, uGrey: { value: 0 }, uStars: { value: 0 }, uEnv: { value: 0 }, uFlash: { value: 0 }, uCloudLit: { value: new THREE.Color() }, uCloudDark: { value: new THREE.Color() }, uSunCol: { value: this.sunCol }, uGround: { value: new THREE.Color() }, uMoonDir: { value: this.moonDir }, uDrift: { value: this.drift }, uCam: { value: new THREE.Vector3() } };
    const vs = (far: boolean) => `varying vec3 vDir; void main(){ vDir=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position=${far ? 'vec4(p.xy,p.w*.999999,p.w)' : 'p'}; }`;
    this.mat = new THREE.ShaderMaterial({ uniforms, vertexShader: vs(true), fragmentShader: SKY_FRAG, side: THREE.BackSide, depthWrite: false, fog: false });
    this.envMat = new THREE.ShaderMaterial({ uniforms: { ...uniforms, uEnv: { value: 1 }, uStars: { value: 0 } }, vertexShader: vs(false), fragmentShader: SKY_FRAG, side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false });
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 24), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 900; this.mesh.name = 'sky';
    const m = new THREE.Mesh(this.mesh.geometry, this.envMat); m.frustumCulled = false; this.envScene.add(m); this.pmrem = new THREE.PMREMGenerator(renderer);
  }
  /** Work out all colours for this moment and write the atmosphere values. */
  update(hour: number, w: Look, time: number, wind: { x: number; z: number }, dt: number, flash: number, cam: THREE.Vector3) {
    sunDirection(hour, DEC, this.sunDir); sunDirection(hour + 11.2, -DEC * .4 + .12, this.moonDir); const e = this.elev = Math.asin(this.sunDir.y) * 180 / Math.PI;
    let i = 0; while (i < PAL.length - 2 && PAL[i + 1][0] < e) i++; const a = PAL[i], b = PAL[i + 1], t = Math.max(0, Math.min(1, (e - a[0]) / (b[0] - a[0]))), m3 = (c: THREE.Color, k: 1 | 2 | 3 | 4) => c.setRGB(mix(a[k][0], b[k][0], t), mix(a[k][1], b[k][1], t), mix(a[k][2], b[k][2], t));
    m3(this.zenith, 1); m3(this.horizon, 2); m3(this.sunside, 3); m3(this.sunCol, 4); const str = mix(a[5], b[5], t);
    this.night = 1 - smoothstep(-7, 1.5, e); this.day = smoothstep(-4, 10, e);
    // under a closed deck everything turns grey; at night the town lights it from below
    const l = (lum(this.zenith) + lum(this.horizon) * 1.15) * .5 * w.bright, g = w.grey, n = this.night, glow = n * (.35 + .65 * w.cover);
    const grey = (c: THREE.Color, k: number, warm: number) => { c.r = mix(c.r, l * k * (.95 + warm), g); c.g = mix(c.g, l * k * 1.0, g); c.b = mix(c.b, l * k * (1.09 - warm), g); };
    grey(this.zenith, 1.12, 0); grey(this.horizon, .98, 0); grey(this.sunside, 1.1, .05 * (1 - n)); this.horizon.r += .017 * glow; this.horizon.g += .0105 * glow; this.horizon.b += .005 * glow; this.sunside.r += .017 * glow; this.sunside.g += .0105 * glow; this.sunside.b += .005 * glow;
    // key light: the sun, or the moon once it is down
    const moon = smoothstep(-5, -9, e) * smoothstep(0, .12, this.moonDir.y); this.strength = moon > 0 ? .5 * moon * Math.max(.18, w.sun) : str * w.sun; this.light.copy(this.sunCol); if (moon > 0) this.light.setRGB(.62, .76, 1); this.lightDir.copy(moon > 0 ? this.moonDir : this.sunDir);
    if (this.lightDir.y < .035) { this.lightDir.y = .035; this.lightDir.normalize(); }
    this.exposure = mix(.86, 1.02, g) * mix(1, 1.9, this.night) * mix(1, 1.12, smoothstep(12, 0, e) * (1 - n)); if (w.bright < 1) this.exposure *= 1 + (1 - w.bright) * .28;
    const u = this.mat.uniforms; u.uCover.value = w.cover; u.uGrey.value = g; u.uStars.value = this.night * (1 - g) * (1 - smoothstep(.75, 1, w.cover)); u.uFlash.value = flash * .8; u.uCam.value.copy(cam);
    const lit = u.uCloudLit.value as THREE.Color, dark = u.uCloudDark.value as THREE.Color, amb = l / Math.max(.3, w.bright);
    lit.copy(this.sunCol).multiplyScalar(str * .3 * (1 - g)); lit.r += mix(this.horizon.r * .45, l * 1.4, g); lit.g += mix(this.horizon.g * .45, l * 1.44, g); lit.b += mix(this.horizon.b * .45, l * 1.5, g);
    dark.setRGB(mix(this.horizon.r * .52 + this.zenith.r * .3, l * .5, g), mix(this.horizon.g * .5 + this.zenith.g * .28, l * .56, g), mix(this.horizon.b * .5 + this.zenith.b * .2, l * .66, g)); if (n > 0) { dark.r += .012 * glow; dark.g += .0075 * glow; dark.b += .004 * glow; lit.r += .01 * glow; lit.g += .008 * glow; lit.b += .007 * glow; }
    (u.uGround.value as THREE.Color).setRGB(.10, .105, .08).multiplyScalar(this.strength * Math.max(0, this.lightDir.y) * .3 + amb * .8);
    this.drift.x += wind.x * dt * .00016; this.drift.y += wind.z * dt * .00016;
    const A = ATM; A[0] = this.sunDir.x; A[1] = this.sunDir.y; A[2] = this.sunDir.z; A[3] = 1; A[4] = this.horizon.r; A[5] = this.horizon.g; A[6] = this.horizon.b; A[7] = 1 / w.vis; A[8] = this.sunside.r; A[9] = this.sunside.g; A[10] = this.sunside.b; A[11] = w.hazeH;
    A[12] = w.base; A[13] = w.soft; A[14] = w.dens; A[15] = w.rag; const hz = .5 * (lum(this.horizon) + lum(lit)) / Math.max(1e-4, lum(this.horizon)), c = mix(hz, 1.02, g); A[16] = this.horizon.r * c + flash * .3; A[17] = this.horizon.g * c + flash * .32; A[18] = this.horizon.b * c + flash * .38; A[19] = time;
    A[20] += wind.x * dt * 1.6; A[21] += wind.z * dt * 1.6; A[22] = 1 - w.cover * .86; A[23] = w.shadow * (moon > 0 ? .5 : 1); A[24] = this.zenith.r; A[25] = this.zenith.g; A[26] = this.zenith.b; A[28] = w.fogD; A[29] = w.fogH;
    this.wait -= dt;
  }
  /** Re-bake the ambient light when the sky has changed enough. */
  bake(scene: THREE.Scene, renderer: THREE.WebGLRenderer, size: number, force = false) {
    const u = this.envMat.uniforms, now = [this.sunDir.x, this.sunDir.y, u.uCover.value, u.uGrey.value, lum(this.zenith), lum(this.horizon), this.horizon.r, 0]; let d = 0; for (let i = 0; i < 8; i++) d = Math.max(d, Math.abs(now[i] - this.last[i]) / (i > 3 ? Math.max(.01, Math.abs(this.last[i])) * 2 : 1));
    if (!force && (d < .035 || this.wait > 0)) return; this.last.set(now); this.wait = 4;
    const xr = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; const rt = this.pmrem.fromScene(this.envScene, 0, .1, 100, { size }); renderer.shadowMap.autoUpdate = xr;
    scene.environment = rt.texture; this.rt?.dispose(); this.rt = rt as any;
  }
}
