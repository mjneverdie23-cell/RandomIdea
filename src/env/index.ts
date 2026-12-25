import * as THREE from 'three';
import type { Ctx, EnvService, System, Weather } from '../core/types.ts';
import { setState } from '../core/state.ts';
import { installAtmosphere, smoothstep } from './atmosphere.ts';
import { cloudNoise } from './noise.ts';
import { Sky } from './sky.ts';
import { WeatherSim } from './weather.ts';
import { Lamps, SunShadow } from './lights.ts';

export function create(): System {
  let sky: Sky, weather: WeatherSim, sun: SunShadow, lamps: Lamps, ambient: THREE.AmbientLight;
  const uniforms: EnvService['uniforms'] = { uTime: { value: 0 }, uWet: { value: 0 }, uNight: { value: 0 }, uSnow: { value: 0 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uSunColor: { value: new THREE.Color() }, uSkyColor: { value: new THREE.Color() }, uWind: { value: new THREE.Vector2() } };
  const refresh = (ctx: Ctx, dt: number) => {
    const w = weather.now; sky.update(ctx.state.hour, w, ctx.time, { x: weather.windX, z: weather.windZ }, dt, weather.flash, ctx.camera.position);
    const L = sun.light; L.color.copy(sky.light); L.intensity = sky.strength; ctx.renderer.toneMappingExposure = sky.exposure; ctx.scene.environmentIntensity = .82 + .25 * sky.night; ambient.color.setRGB(.55, .65, 1); ambient.intensity = .035 + weather.flash * 1.6;
    uniforms.uTime.value = ctx.time; uniforms.uWet.value = weather.wet; uniforms.uSnow.value = weather.snow; uniforms.uNight.value = smoothstep(.15, .8, sky.night + (1 - Math.min(1, w.bright)) * .35 * (1 - sky.day * .4)); uniforms.uSunDir.value.copy(sky.lightDir); uniforms.uSunColor.value.copy(sky.light).multiplyScalar(sky.strength); uniforms.uSkyColor.value.copy(sky.horizon).lerp(sky.zenith, .45); uniforms.uWind.value.set(weather.windX, weather.windZ);
    (ctx.scene.fog as THREE.Fog).color.copy(sky.horizon);
  };
  return {
    name: 'env',
    async init(ctx) {
      installAtmosphere(); const { scene, renderer, settings } = ctx; scene.fog = new THREE.Fog(0xa9bfd0, 1, 1e6);      // the numbers are ignored, see atmosphere.ts
      sky = new Sky(renderer, cloudNoise()); scene.add(sky.mesh); weather = new WeatherSim(ctx); sun = new SunShadow(ctx); lamps = new Lamps(ctx); ambient = new THREE.AmbientLight(0xffffff, .05); scene.add(ambient);
      ctx.env = {
        uniforms, sun: sun.light, render: c => { c.renderer.render(c.scene, c.camera); }, resize() {}, waveHeight: () => 0,
        setWeather(w, seconds = 15) { weather.set(w, seconds); setState(ctx, { weather: w }); ctx.bus.emit('weather', { weather: w }); }, addLamp: (x, y, z, c, r) => lamps.add(x, y, z, c, r),
      };
      refresh(ctx, 0); sky.bake(scene, renderer, settings.quality === 'low' ? 64 : 128, true);
      /** Tests: jump to a weather as if it had lasted for a while, and rebake the ambient light. */
      (window as any).__env = { settle(w: Weather) { weather.settle(w); refresh(ctx, 0); sky.bake(scene, renderer, 128, true); }, sky, weather };
    },
    update(dt, ctx) { if (ctx.state.mode === 'playing') ctx.state.hour = (ctx.state.hour + dt * 24 / Math.max(60, ctx.state.dayLength)) % 24; weather.update(dt, ctx); },
    late(dt, ctx) { (window as any).__camHook?.(); refresh(ctx, dt); sky.bake(ctx.scene, ctx.renderer, ctx.settings.quality === 'low' ? 64 : 128); sun.fit(ctx, sky.lightDir); lamps.update(dt, ctx, sky.night); },
  };
}
