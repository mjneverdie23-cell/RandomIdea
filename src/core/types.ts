/**
 * Shared contracts. World frame: metres, +x east, +y up, +z SOUTH, origin = Torget (fish market), sea level y = 0.
 * Heading convention (vehicles, people, camera): radians, 0 = facing north (-z), positive = clockwise (east = +PI/2).
 *   forward = (sin h, 0, -cos h);  object.rotation.y = -h  for models whose nose points to -z.
 * Change this file only by ADDING optional members; other systems depend on it.
 */
import type * as THREE from 'three';
import type { World } from './world.ts';
import type { RoadGraph } from './roads.ts';
import type { Input } from './input.ts';
import type { Bus } from './events.ts';

export type Quality = 'low' | 'medium' | 'high' | 'ultra';
export interface Settings {
  quality: Quality; shadows: boolean; postfx: boolean; drawDistance: number; pixelRatio: number;
  sfx: number; music: number; mouseSens: number; invertY: boolean; touch: boolean; fov: number; density: number;
}

/** Everything that must survive a save/load. Mutate through helpers in state.ts so the UI hears about it. */
export interface GameState {
  money: number; health: number; armor: number; stamina: number; wanted: number;      // wanted 0..5
  hour: number; dayLength: number;                                                     // hour 0..24, dayLength = real seconds per game day
  weather: Weather; autoWeather: boolean;
  paused: boolean; mode: 'loading' | 'menu' | 'playing' | 'map' | 'phone' | 'dead' | 'busted' | 'photo';
  stats: Record<string, number>; flags: Record<string, boolean | number | string>;
}
export type Weather = 'clear' | 'cloudy' | 'overcast' | 'rain' | 'storm' | 'fog' | 'snow';

export interface System {
  name: string;
  init(ctx: Ctx): Promise<void> | void;
  /** Variable step, once per rendered frame. dt is clamped to 0.1 s and 0 while paused (still called, so menus and cameras can run). */
  update?(dt: number, ctx: Ctx): void;
  /** Fixed 60 Hz step for physics; not called while paused. */
  fixed?(dt: number, ctx: Ctx): void;
  /** Called after every update, before render (camera-dependent work such as LOD, shadow fitting). */
  late?(dt: number, ctx: Ctx): void;
}

export interface Ctx {
  scene: THREE.Scene; camera: THREE.PerspectiveCamera; renderer: THREE.WebGLRenderer;
  world: World; roads: RoadGraph; input: Input; bus: Bus; state: GameState; settings: Settings;
  /** Real elapsed seconds (unpaused). */
  time: number; frame: number;
  env: EnvService; vehicles: VehicleService; player: PlayerService; traffic: TrafficService; people: PeopleService; ui: UiService; audio: AudioService;
  /** Dev/test URL params (see docs/ARCHITECTURE.md). */
  params: URLSearchParams;
  /** Other players in the same city (src/net). */
  net?: NetService;
}

// ---- other players (src/net)
export interface NetService {
  /** Another player sets the clock and the weather. */ following: boolean;
  /** Other players on foot, for drivers to see. */ people: { pos: THREE.Vector3; vel: THREE.Vector3 }[];
  /** Fill a menu page: who is here, name and look. */ page(body: HTMLElement): void;
  /** Short text for the title screen, empty when alone. */ readonly summary: string;
}

// ---- environment (src/env)
export interface EnvService {
  /** Put these in custom shaders: { ...ctx.env.uniforms }. Values are updated in place every frame. */
  uniforms: {
    uTime: { value: number }; uWet: { value: number }; uNight: { value: number }; uSnow: { value: number };   // 0..1
    uSunDir: { value: THREE.Vector3 }; uSunColor: { value: THREE.Color }; uSkyColor: { value: THREE.Color }; uWind: { value: THREE.Vector2 };
  };
  sun: THREE.DirectionalLight;
  /** Replaces renderer.render when post-processing is on. */
  render(ctx: Ctx, dt: number): void;
  resize(w: number, h: number, ctx: Ctx): void;
  /** Visual water height incl. waves; use for boats, swimming. */
  waveHeight(x: number, z: number): number;
  setWeather(w: Weather, seconds?: number): void;
  /** Register a static lamp (street light, sign, lantern). At night env gives the nearest few a real light. */
  addLamp(x: number, y: number, z: number, color?: number, radius?: number): void;
}

// ---- vehicles (src/vehicles)
export type VehicleKind = 'car' | 'van' | 'bus' | 'truck' | 'motorcycle' | 'escooter' | 'bicycle' | 'boat' | 'ferry' | 'tram' | 'train' | 'funicular' | 'gondola';
export interface VehicleSpec {
  id: string; name: string; kind: VehicleKind;
  size: [w: number, h: number, l: number];                     // metres; model centre on ground contact, nose to -z
  wheelbase: number; track: number; mass: number;
  topSpeed: number; accel: number; brake: number; grip: number; steer: number;     // m/s, m/s^2, m/s^2, 0..1.5, rad
  seats: number; colors?: number[]; tags?: string[];           // tags e.g. 'taxi','police','ambulance','delivery','traffic'
  price?: number; sound?: 'electric' | 'petrol' | 'diesel' | 'boat' | 'ship' | 'rail';
}
export interface Vehicle {
  id: number; spec: VehicleSpec; object: THREE.Object3D;
  pos: THREE.Vector3; heading: number; pitch: number; roll: number;
  vel: THREE.Vector3; speed: number;                           // signed forward speed m/s
  /** dynamic: simulated by VehicleService from controls. kinematic: owner writes pos/heading/speed each frame. parked: sleeping, wakes on contact or entry. */
  mode: 'dynamic' | 'kinematic' | 'parked';
  driver: 'player' | 'ai' | 'none'; owner: string;             // owner = system name that spawned it ('traffic', 'scooters', ...)
  controls: { throttle: number; brake: number; steer: number; handbrake: boolean; horn: boolean };    // throttle -1..1 (neg = reverse)
  health: number; lights: boolean; braking: boolean; siren: boolean; blinker: -1 | 0 | 1 | 2; locked: boolean; color: number;
  battery?: number; userData: Record<string, any>;
}
export interface SpawnOpts { color?: number; mode?: Vehicle['mode']; driver?: Vehicle['driver']; owner?: string; y?: number; locked?: boolean }
export interface VehicleService {
  specs: Map<string, VehicleSpec>; all: Set<Vehicle>;
  spawn(specId: string, x: number, z: number, heading: number, o?: SpawnOpts): Vehicle;
  remove(v: Vehicle): void;
  nearest(x: number, z: number, r: number, filter?: (v: Vehicle) => boolean): Vehicle | null;
  within(x: number, z: number, r: number, out?: Vehicle[]): Vehicle[];
  /** Bare visual model (garage previews, cutscenes, long consists built by the transit system). */
  createModel(specId: string, color?: number): THREE.Object3D;
  /** World position/heading for the driver to stand at after leaving, and where to sit while driving. */
  exitPoint(v: Vehicle): THREE.Vector3; /** place 0 is the driver, 1 beside, 2 and up behind */ seat(v: Vehicle, place?: number): { pos: THREE.Vector3; pose: 'sit' | 'stand' | 'ride' | 'hidden' };
  damage(v: Vehicle, amount: number, by?: string): void;
  /** Rental e-scooters (also iterable, one spot per scooter). */
  scooters?: ScooterService;
  /** The running rental, for the HUD and the phone. */
  rental?: { seconds?: number; cost?: number; /** locked speed in km/h, 0 = off */ lock?: number; setLock?(kmh: number): void; unlock(v: Vehicle): void };
}
export interface ScooterSpot { id: number; x: number; y: number; z: number; operator: string; /** percent */ battery: number; busy: boolean }
export interface ScooterService extends Iterable<ScooterSpot> { list: ScooterSpot[]; rent(id: number): boolean; /** the spot this vehicle belongs to */ of?(v: Vehicle): ScooterSpot | null; /** another player rides this scooter */ away?(id: number): void; /** ... and has parked it here */ put?(id: number, p: { x: number; y: number; z: number; heading: number }): void }

// ---- player, NPCs, police (src/people)
export interface PlayerService {
  pos: THREE.Vector3; heading: number; vel: THREE.Vector3; object: THREE.Object3D;
  state: 'foot' | 'vehicle' | 'swim' | 'ragdoll' | 'dead' | 'passenger';
  vehicle: Vehicle | null;
  /** Camera yaw/pitch in the heading convention. */
  yaw: number; pitch: number; view: 'third' | 'first' | 'cinematic';
  enter(v: Vehicle, passenger?: boolean): boolean; exit(): void;
  teleport(x: number, z: number, heading?: number, y?: number): void;
  damage(amount: number, from?: string): void;
  /** Closest "press E" action, offered by any system each frame; the UI shows the winner. */
  offer(a: Interaction): void; interaction: Interaction | null;
}
export interface Interaction { id: string; label: string; key?: 'E' | 'F'; dist: number; run(ctx: Ctx): void }
export interface Ped { id: number; pos: THREE.Vector3; heading: number; vel: THREE.Vector3; kind: 'civilian' | 'police' | 'worker'; state: string; health: number; object: THREE.Object3D | null }
export interface PeopleService {
  all: Set<Ped>; within(x: number, z: number, r: number, out?: Ped[]): Ped[];
  /** A car or fist hit someone. dir = impulse in m/s. */
  hit(p: Ped, dir: THREE.Vector3, damage: number, by: 'player' | 'ai'): void;
  /** Bare animated person for menus, drivers, passengers. */
  createFigure(variant?: number): THREE.Object3D;
  /** How many looks players can choose from, and changing one's own. Look n is createFigure(n). */
  looks?: number[]; setLook?(n: number): void;
}

// ---- traffic + transit (src/traffic)
export interface TransitStop { id: string; name: string; kind: 'tram' | 'train' | 'bus' | 'ferry' | 'funicular' | 'gondola'; x: number; y: number; z: number }
export interface TrafficService {
  stops: TransitStop[];
  /** Route polylines for the map UI. */
  lines: { id: string; name: string; kind: TransitStop['kind']; color: string; pts: [number, number][] }[];
  /** Traffic light for an approach: used by AI and by the wanted system (running reds). */
  signal(nodeId: number, edgeId: number): 'green' | 'amber' | 'red' | null;
  /** May pedestrians cross at this spot now? null = no traffic lights nearby. */
  walk?(x: number, z: number): boolean | null;
  /** Sharing with other players (src/net). quiet = somebody else's cars are shown instead of our own. */
  share?: { quiet: boolean; cars(): Vehicle[]; rides(): { id: string; cars: () => Vehicle[] }[]; table(): number[]; follow(table: number[], age: number): void; /** get aboard scheduled transport beside a friend */ join?(ride: string, car: Vehicle): boolean };
}

// ---- UI + audio + missions (src/ui)
export interface Marker { id: string; x: number; z: number; y?: number; icon: string; color?: string; label?: string; world?: boolean; route?: boolean; radius?: number }
export interface UiService {
  toast(text: string, ms?: number): void;
  subtitle(text: string, ms?: number, who?: string): void;
  big(title: string, sub?: string, kind?: 'pass' | 'fail' | 'info'): void;
  setMarker(m: Marker): void; removeMarker(id: string): void;
  setObjective(text: string | null): void;
  /** GPS line to a point; null clears. */
  setWaypoint(p: { x: number; z: number } | null): void;
}
export interface AudioService {
  /** One-shot; pos makes it 3D. Names are listed in src/ui/audio. */
  play(name: string, o?: { pos?: THREE.Vector3; vol?: number; rate?: number }): void;
  /** Persistent loop you update every frame; vol 0 when silent. */
  loop(name: string, id: string, o: { pos?: THREE.Vector3; vol: number; rate?: number }): void;
  stop(id: string): void;
}

export interface Events {
  'state': { key: keyof GameState };
  'mode': { mode: GameState['mode'] };
  'settings': Settings;
  'player:enter': { vehicle: Vehicle }; 'player:exit': { vehicle: Vehicle };
  'player:damage': { amount: number; from?: string; /** where it came from, for the direction arc */ x?: number; z?: number }; 'player:dead': {}; 'player:busted': {}; 'player:respawn': {};
  /** Anything the police care about. severity 1..5 */
  'crime': { type: 'hit-ped' | 'steal' | 'assault' | 'crash' | 'police' | 'red-light' | 'speeding' | 'explosion'; severity: number; x: number; z: number };
  'vehicle:crash': { vehicle: Vehicle; impulse: number; x: number; z: number };
  'vehicle:destroyed': { vehicle: Vehicle };
  'scooter:rent': { vehicle: Vehicle }; 'scooter:return': { vehicle: Vehicle; cost: number; seconds: number };
  'transit:board': { stop: TransitStop }; 'transit:alight': { stop: TransitStop };
  'mission:start': { id: string }; 'mission:end': { id: string; success: boolean };
  'weather': { weather: Weather };
}
