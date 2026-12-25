import test from 'node:test'; import assert from 'node:assert/strict'; import * as THREE from 'three';
import { TilesRenderer } from '3d-tiles-renderer/three'; import { ReorientationPlugin } from '3d-tiles-renderer/three/plugins';
test('Google tiles line up with the game map (lat/lon -> world)', () => {
  const t = new TilesRenderer('x'), r = new ReorientationPlugin({}) as any, D = Math.PI / 180; r.tiles = t; r.transformLatLonHeightToOrigin(60.3930 * D, 5.3240 * D, 0);
  const h = new THREE.Group(); h.rotation.y = Math.PI; h.add(t.group); h.updateMatrixWorld(true);
  const at = (la: number, lo: number, z = 0) => { const v = new THREE.Vector3(); (t.ellipsoid as any).getCartographicToPosition(la * D, lo * D, z, v); return v.applyMatrix4(t.group.matrixWorld); };
  // expected values from the pipeline projection (tools/pipeline/common.py to_world)
  for (const [la, lo, x, z] of [[60.3930, 5.3240, 0, 0], [60.4000, 5.3240, 0, -779.96], [60.3930, 5.3440, 1103.56, 0.17], [60.3775, 5.3870, 3478.12, 1725.4]]) { const p = at(la, lo); assert.ok(Math.hypot(p.x - x, p.z - z) < 4, `${la},${lo}: ${p.x.toFixed(1)},${p.z.toFixed(1)} vs ${x},${z}`); }
  assert.ok(Math.abs(at(60.3930, 5.3240, 50).y - 50) < .01);
});
