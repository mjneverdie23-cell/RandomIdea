/** Minimal stand-ins so the game boots when a system is missing, disabled (?sys=) or failed to load. */
import * as THREE from 'three';
import type { AudioService, Ctx, EnvService, PeopleService, PlayerService, TrafficService, UiService, VehicleService } from './types.ts';
export function stubEnv(scene: THREE.Scene): EnvService {
  const sun = new THREE.DirectionalLight(0xfff1dd, 3); sun.position.set(200, 300, 150); scene.add(sun, new THREE.HemisphereLight(0xbcd4ee, 0x55604a, 1.6)); scene.background = new THREE.Color(0xa9bfd0); scene.fog = new THREE.Fog(0xa9bfd0, 600, 5000);
  return { uniforms: { uTime: { value: 0 }, uWet: { value: 0 }, uNight: { value: 0 }, uSnow: { value: 0 }, uSunDir: { value: new THREE.Vector3(.5, .75, .4).normalize() }, uSunColor: { value: new THREE.Color(0xfff1dd) }, uSkyColor: { value: new THREE.Color(0xa9bfd0) }, uWind: { value: new THREE.Vector2(1, .3) } }, sun, render: c => c.renderer.render(c.scene, c.camera), resize() {}, waveHeight: () => 0, setWeather() {}, addLamp() {} };
}
const no = () => {};
export const stubVehicles = (): VehicleService => ({ specs: new Map(), all: new Set(), spawn() { throw new Error('vehicles system not loaded'); }, remove: no, nearest: () => null, within: (_x, _z, _r, o = []) => o, createModel: () => new THREE.Group(), exitPoint: v => v.pos.clone(), seat: v => ({ pos: v.pos, pose: 'sit' }), damage: no });
export const stubPeople = (): PeopleService => ({ all: new Set(), within: (_x, _z, _r, o = []) => o, hit: no, createFigure: () => new THREE.Group() });
export const stubTraffic = (): TrafficService => ({ stops: [], lines: [], signal: () => null });
export const stubUi = (): UiService => ({ toast: t => console.info('[toast]', t), subtitle: no, big: no, setMarker: no, removeMarker: no, setObjective: no, setWaypoint: no });
export const stubAudio = (): AudioService => ({ play: no, loop: no, stop: no });
export const stubPlayer = (): PlayerService => ({ pos: new THREE.Vector3(0, 2, 0), heading: 0, vel: new THREE.Vector3(), object: new THREE.Group(), state: 'foot', vehicle: null, yaw: 0, pitch: 0, view: 'third', enter: () => false, exit: no, teleport(x, z) { this.pos.set(x, 2, z); }, damage: no, offer: no, interaction: null });
/** ?fly=1 free camera: WASD + mouse drag, shift = fast. Also used for screenshots (?pos=x,z&alt=&yaw=&pitch=). */
export class FlyCam {
  yaw = 0; pitch = -.25; pos = new THREE.Vector3();
  constructor(ctx: Ctx) {
    const p = ctx.params, [x, z] = (p.get('pos') ?? '-60,160').split(',').map(Number), rad = Math.PI / 180; this.pos.set(x, 0, z);
    this.pos.y = p.has('y') ? +p.get('y')! : ctx.world.heightAt(x, z) + +(p.get('alt') ?? 40); this.yaw = +(p.get('yaw') ?? 0) * rad; this.pitch = +(p.get('pitch') ?? -15) * rad;
  }
  update(dt: number, ctx: Ctx) {
    const i = ctx.input; this.yaw += i.look.x; this.pitch = Math.max(-1.55, Math.min(1.55, this.pitch - i.look.y)); const s = (i.held('sprint') ? 220 : 40) * dt, c = Math.cos(this.pitch);
    const f = new THREE.Vector3(Math.sin(this.yaw) * c, Math.sin(this.pitch), -Math.cos(this.yaw) * c); this.pos.addScaledVector(f, i.move.y * s); this.pos.x += Math.cos(this.yaw) * i.move.x * s; this.pos.z += Math.sin(this.yaw) * i.move.x * s;
    ctx.camera.position.copy(this.pos); ctx.camera.lookAt(this.pos.clone().add(f)); ctx.player.pos.copy(this.pos);
  }
}
