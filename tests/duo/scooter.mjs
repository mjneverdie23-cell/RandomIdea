/** Rental scooters are the same ones for everybody. */
const F = "const f=[...N.friends.values()][0];", spot = i => `const L=c.vehicles.scooters.list,s=L.find(q=>q.id===${i});`;
export default async ({ check, run, wait, shot }) => {
  const id = await run(0, "const L=c.vehicles.scooters.list.filter(s=>!s.fallen&&s.battery>40);L.sort((a,b)=>Math.hypot(a.x,a.z-50)-Math.hypot(b.x,b.z-50));const s=L[0];c.player.teleport(s.x+1,s.z,0);return s.id"); await run(1, spot(id) + "c.player.teleport(s.x+4,s.z+1,0);return 1"); await wait(1.5);
  const a = await run(0, `return {ok:c.vehicles.scooters.rent(${id}),v:c.player.vehicle?.spec.id}`); await wait(1); const b = await run(1, F + spot(id) + "return {away:!!s.away,none:!s.v,driving:f.driving,spec:f.vehicle?.spec.id,n:[...c.vehicles.all].filter(v=>v.spec.id==='escooter'&&v.pos.distanceTo(f.pos)<.25).length,rent:c.vehicles.scooters.rent(" + id + ")}");
  check('A rents, B sees A riding that very scooter', a.ok && b.away && b.none && b.driving && b.spec === 'escooter' && b.n === 1, a, b);
  await run(0, "c.input.virtual.y=1;return 1"); await wait(2.5); if (process.env.SHOT) await shot(1, process.env.SHOT + '-ride.png', 16); await run(0, "c.input.virtual.y=-1;return 1"); await wait(1.3); await run(0, "c.input.virtual.y=0;c.player.exit();return 1"); await wait(1.5);
  const [p, q] = await Promise.all([0, 1].map(i => run(i, spot(id) + "return {x:s.x,z:s.z,busy:s.busy,away:!!s.away}"))); check('parked at the same place for both', !q.away && !q.busy && Math.hypot(p.x - q.x, p.z - q.z) < .3, p, q); await wait(4.5);
  await run(1, spot(id) + "c.player.teleport(s.x+1,s.z,0);return 1"); await wait(1); const r = await run(1, `return c.vehicles.scooters.rent(${id})`); await wait(1); const s = await run(0, F + spot(id) + "return {away:!!s.away,driving:f.driving,spec:f.vehicle?.spec.id}"); check('B rents the same scooter afterwards', r && s.away && s.driving && s.spec === 'escooter', r, s);
};
