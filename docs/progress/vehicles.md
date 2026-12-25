# Vehicles

Code in `src/vehicles`: `specs.ts` (all ids and handling numbers) · `geo.ts` (mesh builder) · `models.ts` (procedural models, wheels) · `render.ts` (instanced drawing, lights, LOD, glow) · `physics.ts` (road, boat, collisions) · `fx.ts` (smoke, fire, wakes, skids) · `index.ts` (service, damage).

- `vehicle.object` is an empty Object3D that carries the transform; the pictures are instanced meshes. Attach a rider to it if needed.
- Transform convention: `rotation.set(pitch, -heading, -roll, 'YXZ')`, pitch > 0 nose up, roll > 0 right side down.
- `createModel(id, color)` is a stand-alone group; `userData.state(head, brake, blink)` changes its lights (blink: 1 left, 2 right, 3 both, +4 siren).
- `vehicle:crash` impulse is the change of speed in m/s. Health 38 smokes, 18 dark smoke, 0 burns ~6 s and explodes.
- Useful `userData`: `limit` (0..1 of top speed), `noEnter`, `invincible`, `ghost` (no vehicle contact), `rail` (never pushed).
- Colliders may carry `data.knock(vx, vz, vehicle)`: a hit above 3 m/s calls it and the vehicle drives on (signs, bins).

- `scooters.ts`: 700 seeded rental spots. Within 170 m of the player a spot is a real parked `Veh` (owner `scooters`, locked so only E works), further out it is only drawn. `ctx.vehicles.scooters` = `{ list, rent(id), zones }` and is iterable; `ctx.vehicles.rental` = `{ seconds, cost, zone, unlock(v) }`.
- `loader.ts`: which GLB each id uses, plus extras (taxi sign, light bars, cabin). Remaining ids use the procedural model.
- Rebuild a car, run from the folder holding `raw/` (downloads are not in git): `python tools/assets/vehicles/convert.py <ids>`, `blender -b --factory-startup --python tools/assets/vehicles/lod.py -- <ids>`, `python tools/assets/vehicles/pack.py <ids>`.
- Moored boats belong to `src/traffic/ships.ts`: 46 motorboats and 24 RIBs in Vågen and Puddefjorden, unlocked, so nothing is added here.

## Done
- Service, physics (road, two-wheelers, boats), damage, fire, explosion, wakes and skids.
- Scooters: rent, 50 km/h top speed, no slow zones, speed lock on T (off, 10, 20, 35, 50 km/h; brake pauses, throttle resumes) as the user asked on 25 Dec, battery, park and pay, fee when lost in water.
- GLB cars: hatchback, sedan, estate, taxi, police, suv, ev, sports, van, delivery, ambulance, truck. 1.7 MB with the atlas.

## Measured headlessly
- 0-50 km/h: hatchback 3.0 s, van 3.5, bus 6.9, ev 2.1. Braking from 50: 9 m, van 10, bus 14.
- 11.5 % hill: every type climbs, bus 21 km/h after 12 m. Wall in a hatchback: 30 km/h leaves health 91, 50 leaves 77, 72 leaves 57.
- Off a quay: floats about 8 s, then sinks.

## Known problems
- The bus and all two-wheelers are procedural. The ev and sports models are plain close up.
- Not checked by eye: siren and indicators while driving, explosion and smoke look, hitting pedestrians, frame cost with 60 vehicles.
- Scooter riders are thrown off by any hit above 5 m/s, also from traffic in the road centre.

## Next
Better bus model, a few parked special cars, V-shaped boat wakes.
