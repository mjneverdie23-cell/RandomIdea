# UI (`src/ui`)
Done: UiService, HUD, minimap with cached vector tiles, GPS, world markers.
Next: full map, menus, phone, touch, audio, shops.
## For other systems
- `ctx.ui.setMarker({ id, x, z, icon, world: true })` puts a light column with distance in the world; `route: true` starts GPS. Icon names: `src/ui/icons.ts`.
- `player:damage` may carry `x`, `z` of the attacker to show the direction.
- Sound names: see `src/ui/audio/index.ts`. Engines, sirens, horns, tram and ferry sounds, rain, wind, gulls and bells are automatic; do not play them yourself.
