/** Two players starting at the same spot stand beside each other, and the menu page shows the friend. */
export default async ({ P, check, run, wait, shot }) => {
  const d = await run(1, "await new Promise(r=>setTimeout(r,2500));const f=[...N.friends.values()][0];return {d:+f.pos.distanceTo(c.player.pos).toFixed(2),state:c.player.state}"); check('they do not stand inside each other', d.d > 1 && d.d < 4, d);
  if (process.env.SHOT) { await run(0, "c.player.yaw+=.6;return 1"); await shot(0, process.env.SHOT + '-start.png', 12); await P[0].keyboard.press('Escape'); await wait(.6); await P[0].evaluate("[...document.querySelectorAll('button')].find(b=>/Play together/.test(b.textContent)&&b.offsetParent)?.click()"); await wait(1.5); await P[0].screenshot({ path: process.env.SHOT + '-page.png' }); }
};
