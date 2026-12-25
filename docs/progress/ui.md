# UI (`src/ui`)
`index.ts` wires everything and owns the modes (title, play, pause, map, phone, photo). `hud.ts`, `minimap.ts`, `maptiles.ts` (cached vector tiles), `gps.ts`, `markers.ts`, `bigmap.ts`, `menus.ts`, `save.ts`, `cinema.ts` (title flight, photo mode), `phone.ts`, `taxi.ts`, `shops.ts`, `touch.ts`, `places.ts` (districts, landmarks, shops), `audio/` (synth bank, engine, radio).
## Done
HUD, minimap, GPS, world markers, full map, title, menus, saves, photo mode, sound with radio and menu theme.
## Next
Phone check, touch check, language option, shops check. Missions were dropped by the user.
## For other systems
- `ctx.ui.setMarker({ id, x, z, icon, world: true })` puts a light column with distance in the world; `route: true` starts GPS. Icon names: `icons.ts`.
- `player:damage` may carry `x`, `z` of the attacker to show the direction.
- Sound names are listed at the top of `audio/index.ts`; `tests/audio.test.ts` fails when code plays a name that is not in the bank. Engines, tyres, crashes, sirens, horns, tram bells, ferry horns, rain, wind, waves, gulls, church bells and city hum are automatic; do not play them yourself.
- Console: `__ui` (menus, map, phone, audio, taxi, gps, startPhoto(), openMap(), pause(), play()).
