# UI (`src/ui`)
`index.ts` wires everything and owns the modes (title, play, pause, map, phone, photo). `hud.ts`, `minimap.ts`, `maptiles.ts` (cached vector tiles), `gps.ts` (own A* for cars and walkers), `markers.ts`, `bigmap.ts`, `menus.ts`, `save.ts`, `cinema.ts` (title flight, photo mode), `phone.ts`, `taxi.ts`, `shops.ts`, `touch.ts`, `places.ts` (districts, landmarks, shops), `i18n.ts`, `audio/` (synth bank, engine, radio).
## Done
- HUD, minimap, GPS, world markers, full map with clustered scooters, title, menus, saves, photo mode, touch controls, sound, radio, menu theme.
- Phone: map, scooters, taxi, weather, music, camera, photos, contacts, messages. Missions were dropped by the user.
- English and Norwegian. Default follows the browser; Settings has a switch; `?lang=no|en` forces one.
- Shops: 9 food places heal 40, 5 garages repair the car you sit in.
- Scooter speed lock: sign in the speed panel, touch button, phone buttons, key T (the lock itself is in `src/vehicles`).
## Next
- Real device test: touch feel, sound balance by ear, frame rate of the map while tiles are painted.
- More place labels on the map when zoomed far in.
## Known problems
- The map paints its background tile by tile, so the first opening shows dark areas for a moment on slow machines.
- Where no legal way exists the GPS may lead a car through a one-way street the wrong way.
- All sound is synthesised; voices are short wordless calls.
- Map credits stay in English because they are the licence texts.
## For other systems
- Write interface text in English. Add the Norwegian to `i18n.ts` (`NO` for fixed text, `PAT` for text with numbers or names). `(await import('/src/ui/i18n.ts')).missing` in the console lists untranslated text seen so far.
- `ctx.ui.setMarker({ id, x, z, icon, world: true })` puts a light column with distance in the world; `route: true` starts GPS. Icon names: `icons.ts`.
- `player:damage` may carry `x`, `z` of the attacker to show the direction.
- Sound names are listed at the top of `audio/index.ts`; `tests/audio.test.ts` fails when code plays a name that is not in the bank. Engines, tyres, crashes, sirens, horns, tram bells, ferry horns, rain, wind, waves, gulls, church bells and city hum are automatic; do not play them yourself.
- Console: `__ui` (menus, map, phone, audio, taxi, gps, startPhoto(), openMap(), pause(), play()).
