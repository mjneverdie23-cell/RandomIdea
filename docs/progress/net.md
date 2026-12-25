# Playing together (`src/net`)

Everyone who has the claude.ai page open and plays is in the same city. Uses the page's `room` (presence only) and `user` (names). No server of our own, no chat (the user did not want it).

## Files
- `proto.ts` what is sent (short arrays, at most 4000 bytes) and reading it safely; `track.ts` clock sync and smoothing; both pure, tested in `tests/net.test.ts`
- `room.ts` the line: `window.claude.use('room')` when hosted, `?net=local` = other tabs of the same browser
- `cars.ts` vehicles. One owner at a time; getting in or knocking a car over takes it over (`epoch` + peer decide). Ids: `peer:vehicleId`, scooters `s:<spot>`
- `friend.ts` the figure, `hud.ts` name tags and list, `page.ts` the menu page, `index.ts` ties it together
- Hooks elsewhere: `traffic.share`, `src/traffic/timetable.ts`, `scooters.of/away/put`, `people.looks/setLook`, `vehicles.seat(v, place)`

## Rules
- Whoever has played longest sets the clock, weather, tram timetable and nearby traffic; the next one takes over when they leave or sit in the menu.
- Positions are stamped with the time the physics has reached (`stamp`), not the wall clock: otherwise friends' cars jitter.
- Not shared: passers-by, police and wanted level, money. Players cannot hurt each other.
- Only signed-in people who were invited to the artifact connect. Visitors through a public link play alone.
- A new version of the artifact reloads everyone.

## Testing
- `node tools/duo.mjs tests/duo/<car|scooter|city|page|start>.mjs`: two real games in one browser. Two scenarios at a time at most.
- `node tools/hosttest.mjs out.png --friend --params "nomenu=1&q=low"`: the packed build with a stand-in for the page's room.

## Known limits
- Never tried between two real computers; network delay is only simulated by the local line.
- Friends far apart see their own traffic; it becomes shared within about 300 m.
