# Traffic and transit (src/traffic)
Pure logic (runs in node, no three.js): `util.ts`, `lanes.ts` (lanes, junction movements, roundabouts), `cars.ts` (RoadSim: driving, yielding, signals), `signals.ts`, `crossings.ts` (tram crossings, tram-only streets), `parked.ts` (parking slots), `tram.ts` (TramSim).
Game glue: `index.ts`, `bodies.ts` (VehicleService bridge, obstacles, visibility), `fleet.ts` (car mix, density by hour, parked streaming), `bybanen.ts`, `railview.ts`, `platforms.ts`, `signalview.ts`, `ships.ts`, `trains.ts`, `lifts.ts`, `rides.ts` (board and leave with E).
Data: `tools/pipeline/routes.py` writes `public/data/routes.bin` (tracks, stops, berths, sailing routes). Run it after `build.py`.

## Done
- Moving cars, vans, trucks and buses, parked cars, 86 signalled junctions.
- Bybanen 1 and 2 with platforms, masts, crossings; trains Bergen - Ulriken tunnel and back; Fløibanen; Ulriksbanen; harbour ships and moored boats.
- Rides checked in the browser: train round trip, both lifts up and down, Bybanen Byparken - Nonneseter - Bystasjonen, the ferry Beffen across Vågen both ways (Bradbenken - Nykirkekaien, about 100 s).
- Express boats, the car ferry and big moored ships cannot be boarded and show no prompt.
- Tests: `tests/traffic.test.ts` (tracks, trams, traffic around Torget and Danmarks plass).

## For the others
- `ctx.traffic.stops`, `lines` (map), `signal(node, edge)`, `walk(x, z)` (true = people may cross, null = no lights near).
- `tr=-cars,-tram,-ships,-trains,-lifts` switches parts off, `cars=0.5` scales the traffic. `__game.traffic.debug` has everything inside.
- Moored small boats come from the `berth` routes here; the vehicles system should not add more.
- `src/core/world.ts` lifts the Bygarasjen building to 5.2 m so the tram and buses run underneath.
- Kaigaten and a few other streets that share the track are closed to AI cars (`tramOnly`), not to the player.

## Measured (5 simulated minutes each, 50 cars, game without city and env)
| Place | Mean speed | Stuck cars removed | Overlapping pairs | Traffic update |
|---|---|---|---|---|
| Torget | 18 km/h | 4 | 3 | 0.23 ms |
| Danmarks plass | 25 km/h | 0 | 2 | 0.29 ms |
| Nygårdsbroen | 23 km/h | 0 | 0 | 0.59 ms |

The first frame after a start or a jump fills the streets and takes 50 to 130 ms.

## Next
- Bus stops: `sim.busStops` (way -> metres) is read but never filled, so buses do not stop.
- Lightly bumped AI cars stay abandoned with hazard lights; let them drive on.
- Express boats could become a round trip like the train.

## Known problems
- Småstrandgaten (116, -32): left turners can wait over 40 s in dense traffic, then they are removed once out of view (after 90 s even in view).
- Turning buses can clip a waiting car for a moment in tight junctions (254, -216; 538, 2124).
- Streets too narrow for a parked car beside a free lane have none; this halved kerb parking around Danmarks plass.
