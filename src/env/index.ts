import * as THREE from 'three';
import type { Ctx, EnvService, System, Weather } from '../core/types.ts';
import { setState } from '../core/state.ts';
import { installAtmosphere, smoothstep } from './atmosphere.ts';
import { cloudNoise } from './noise.ts';
import { Sky } from './sky.ts';
import { WeatherSim } from './weather.ts';
import { Lamps, SunShadow } from './lights.ts';
import { Water } from './water.ts';
import { Precip } from './precip.ts';
import { Forest, leafUniforms } from './trees.ts';
import { Grass } from './grass.ts';
import { Post, SSR_BODY, SSR_PARS } from './post.ts';
import { buildFar } from './far.ts';
import { loadFoliage } from './treegen.ts';

export function create(): System {
  let sky: Sky, weather: WeatherSim, sun: SunShadow, lamps: Lamps, ambient: THREE.AmbientLight, fill: THREE.HemisphereLight, water: Water, precip: Precip, forest: Forest, grass: Grass, post: Post | null = null; const hill = new THREE.Color(), drop = new THREE.Color(), rainNow = { value: 0 };
  const uniforms: EnvService['uniforms'] = { uTime: { value: 0 }, uWet: { value: 0 }, uNight: { value: 0 }, uSnow: { value: 0 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uSunColor: { value: new THREE.Color() }, uSkyColor: { value: new THREE.Color() }, uWind: { value: new THREE.Vector2() } };
  const refresh = (ctx: Ctx, dt: number) => {
    const w = weather.now; sky.update(ctx.state.hour, w, ctx.time, { x: weather.windX, z: weather.windZ }, dt, weather.flash, ctx.camera.position);
    const L = sun.light; L.color.copy(sky.light); L.intensity = sky.strength; ctx.renderer.toneMappingExposure = sky.exposure; ctx.scene.environmentIntensity = .78 + .29 * sky.night; ambient.color.setRGB(.55, .65, 1); ambient.intensity = .035 + weather.flash * 1.6;
    // light bounced between houses and clouds: neutral, so white walls stay white in the shade
    const lh = sky.horizon.r * .3 + sky.horizon.g * .6 + sky.horizon.b * .1, fk = (1.35 + .95 * w.shadow + .55 * w.grey) * lh; fill.color.setRGB(1.03, 1, .95); fill.groundColor.setRGB(.55, .5, .43); fill.intensity = fk + .07 * sky.night;
    uniforms.uTime.value = ctx.time; uniforms.uWet.value = weather.wet; uniforms.uSnow.value = weather.snow; uniforms.uNight.value = smoothstep(.15, .8, sky.night + (1 - Math.min(1, w.bright)) * .35 * (1 - sky.day * .4)); uniforms.uSunDir.value.copy(sky.lightDir); uniforms.uSunColor.value.copy(sky.light).multiplyScalar(sky.strength); uniforms.uSkyColor.value.copy(sky.horizon).lerp(sky.zenith, .45); uniforms.uWind.value.set(weather.windX, weather.windZ);
    (ctx.scene.fog as THREE.Fog).color.copy(sky.horizon);
    hill.setRGB(.035, .045, .028).multiplyScalar(sky.strength * .3 * Math.max(.1, sky.lightDir.y) + (sky.zenith.g + sky.horizon.g) * .8); hill.lerp(sky.horizon, Math.min(.9, 1 - Math.exp(-1500 / w.vis))); rainNow.value = w.rain; drop.copy(sky.horizon).lerp(sky.zenith, .3).multiplyScalar(1.5); const el = ctx.scene.environmentIntensity, ws = Math.hypot(weather.windX, weather.windZ) || 1; forest.bill.uAmbUp.value.copy(sky.zenith).lerp(sky.horizon, .5).multiplyScalar(el * 1.05).addScalar(fk / Math.PI * .9); forest.bill.uAmbDn.value.setRGB(.5, .5, .4).multiply(sky.horizon).multiplyScalar(el * .75).addScalar(fk / Math.PI * .45); leafUniforms.uWave.value.set(weather.windX / ws, weather.windZ / ws, Math.min(1.3, ws / 14)); forest.update(ctx); grass.update(ctx, !dt); precip.update(ctx, w.rain, w.snow, weather.windX, weather.windZ, drop, !dt); water.update(dt, w.wind, w.rain, ctx.camera.position, hill);
  };
  return {
    name: 'env',
    async init(ctx) {
      installAtmosphere(); const { scene, renderer, settings } = ctx; scene.fog = new THREE.Fog(0xa9bfd0, 1, 1e6);      // the numbers are ignored, see atmosphere.ts
      const noise = cloudNoise(); sky = new Sky(renderer, noise); scene.add(sky.mesh); weather = new WeatherSim(ctx); sun = new SunShadow(ctx); lamps = new Lamps(ctx); ambient = new THREE.AmbientLight(0xffffff, .05); fill = new THREE.HemisphereLight(0xffffff, 0x888888, 1); scene.add(ambient, fill);
      ctx.env = {
        uniforms, sun: sun.light, render: c => {
          const q = c.settings.quality; if (!c.settings.postfx || q === 'low' || q === 'medium') { if (post) post.prev.uPrevNF.value.z = 0; c.renderer.render(c.scene, c.camera); return; }
          if (!post) { post = new Post(); water.setSSR(SSR_PARS, SSR_BODY, post.prev); }
          post.render(c, { sun: sky.sunDir, sunCol: sky.sunCol, shaft: weather.now.sun * smoothstep(-2, 3, sky.elev) * (.16 + .3 * smoothstep(25, 4, sky.elev)), night: sky.night, wet: weather.now.rain, streets: smoothstep(.25, .8, weather.wet) * (1 - weather.snow) });
        }, resize() {}, waveHeight: (x, z) => water.height(x, z),
        setWeather(w, seconds = 15) { weather.set(w, seconds); setState(ctx, { weather: w }); ctx.bus.emit('weather', { weather: w }); }, addLamp: (x, y, z, c, r) => lamps.add(x, y, z, c, r),
      };
      (ctx.env as any).rainNow = rainNow;
      water = new Water(ctx, noise); if (settings.postfx && (settings.quality === 'high' || settings.quality === 'ultra')) { post = new Post(); water.setSSR(SSR_PARS, SSR_BODY, post.prev); } precip = new Precip(ctx); forest = new Forest(ctx); const leaf = await loadFoliage(settings.quality === 'low'); await forest.load(ctx, leaf); grass = new Grass(ctx, leaf, forest.group); await buildFar(ctx); refresh(ctx, 0); sky.bake(scene, renderer, settings.quality === 'low' ? 64 : 128, true);
      /** Tests: jump to a weather as if it had lasted for a while, and rebake the ambient light. */
      (window as any).__env = { settle(w: Weather) { weather.settle(w); water.settle(weather.now.wind); refresh(ctx, 0); sky.bake(scene, renderer, 128, true); }, sky, weather, forest, water };
    },
    update(dt, ctx) { dt = Math.max(0, dt); if (ctx.state.mode === 'playing') ctx.state.hour = (ctx.state.hour + dt * 24 / Math.max(60, ctx.state.dayLength)) % 24; weather.update(dt, ctx); },
    late(dt, ctx) { dt = Math.max(0, dt); (window as any).__camHook?.(); refresh(ctx, dt); sky.bake(ctx.scene, ctx.renderer, ctx.settings.quality === 'low' ? 64 : 128); if (ctx.camera.far < 36000) { ctx.camera.far = 36000; ctx.camera.updateProjectionMatrix(); } sun.fit(ctx, sky.lightDir); lamps.update(dt, ctx, sky.night); },
  };
}
