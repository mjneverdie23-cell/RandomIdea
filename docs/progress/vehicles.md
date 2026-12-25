# Vehicles

Code in `src/vehicles`: `specs.ts` (all ids and handling numbers) · `geo.ts` (mesh builder) · `models.ts` (procedural models, wheels) · `render.ts` (instanced drawing, lights, LOD, glow) · `physics.ts` (road, boat, collisions) · `fx.ts` (smoke, fire, wakes, skids) · `index.ts` (service, damage).

- `vehicle.object` is an empty Object3D that carries the transform; the pictures are instanced meshes. Attach a rider to it if needed.
- Transform convention: `rotation.set(pitch, -heading, -roll, 'YXZ')`, pitch > 0 nose up, roll > 0 right side down.
- `createModel(id, color)` is a stand-alone group; `userData.state(head, brake, blink)` changes its lights (blink: 1 left, 2 right, 3 both, +4 siren).
- `vehicle:crash` impulse is the change of speed in m/s. Health 38 smokes, 18 dark smoke, 0 burns ~6 s and explodes.
- Useful `userData`: `limit` (0..1 of top speed), `noEnter`, `invincible`, `ghost` (no vehicle contact), `rail` (never pushed).
- Colliders may carry `data.knock(vx, vz, vehicle)`: a hit above 3 m/s calls it and the vehicle drives on (signs, bins).

## Done
Service, procedural models for every id, road, two-wheeler and boat physics, damage.
## Next
Real car models, rental scooters, moored boats, wakes and polish.
