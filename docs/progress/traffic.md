# Traffic and transit (src/traffic)
Pure logic (node-testable, no three.js): `util.ts`, `lanes.ts` (lane geometry, junction movements, roundabouts), `cars.ts` (RoadSim: driving, yielding, signals, buses), `parked.ts` (deterministic parking slots).
Game glue: `index.ts`, `bodies.ts` (VehicleService bridge with box fallback, obstacles, visibility), `fleet.ts` (car mix, density by hour, streaming parked cars).

## Done
- Moving traffic, parked cars.
## Next
Signals, Bybanen, ferries, trains, Fløibanen, Ulriksbanen.
