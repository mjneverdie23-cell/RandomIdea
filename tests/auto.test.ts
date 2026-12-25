import test from 'node:test'; import assert from 'node:assert/strict';
import { AutoQuality, STEPS, startStep } from '../src/core/auto.ts';
const play = (a: AutoQuality, fps: number, secs: number) => { let k = 0; for (let t = 0; t < secs; t += 1 / fps) if (a.frame(1 / fps)) k++; return k; };
test('a fast machine keeps high quality', () => { const a = new AutoQuality(0); assert.equal(play(a, 60, 120), 0); assert.equal(a.step, 0); });
test('a slow machine goes down one step at a time and stops at the last', () => { const a = new AutoQuality(0); assert.equal(play(a, 30, 9), 1); assert.equal(a.step, 1); play(a, 30, 120); assert.equal(a.step, STEPS.length - 1); assert.equal(play(a, 5, 60), 0); });
test('it stops going down once the speed is good', () => { const a = new AutoQuality(0); play(a, 30, 9); assert.equal(play(a, 55, 60), 0); assert.equal(a.step, 1); });
test('pauses and the first seconds do not count', () => { const a = new AutoQuality(0); assert.equal(play(a, 10, 3), 0); play(a, 60, 6); play(a, 20, 2); a.reset(); assert.equal(play(a, 60, 20), 0); });
test('start level', () => { assert.equal(startStep(null, false), 0); assert.equal(startStep(null, true), 4); assert.equal(startStep('2', true), 2); assert.equal(new AutoQuality(startStep('99', false)).step, STEPS.length - 1); });
