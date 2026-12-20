// Read-only checks against the pinned Q kernel. This does not exercise game input.
const fs = require('node:fs');
const vm = require('node:vm');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const path = process.argv[2];
if (!path) throw Error('Usage: node tools/reference_kernel_health.cjs /path/to/pinned-Q.html');
const bytes = fs.readFileSync(path);
const hash = crypto.createHash('sha256').update(bytes).digest('hex');
assert.equal(hash, '17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98',
             'Use the specified Q reference, not 0.8.3 or an edited candidate');
const scripts = [...bytes.toString('utf8').matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const context = {console};
context.window = context;
context.globalThis = context;
context.document = {currentScript: {textContent: scripts[1]}, getElementById: () => null};
vm.createContext(context);
for (const script of scripts.slice(0, 2)) vm.runInContext(script, context, {timeout: 10000});
const B = context.BallPhysics;
assert.equal(B.R, .0366);
assert.equal(B.MASS, .145);
const params = {speed: 108, rpm: 1500, axis: 7, gyro: 10, phase: 180,
 preset: 'four', seamOn: true, seam: .07, drag: .34, lift: 1, wind: [.2, 0, -.1],
 ground: false, aeroModel: 'D'};
B.validate({...params, rx:0, ry:1.85, extension:0, tx:0, ty:1.2});
function run(distance, frames) {
 let state = {t: 0, distance: 0, p: [0, 1.85, 0], v: [0, 2, -30], q: B.initial(params)};
 let acc = 0, ticks = 0, arrival = null;
 for (const delta of frames) {
  acc += delta;
  while (acc + 1e-10 >= .002) {
   state = B.step(state, .002, params); acc -= .002; ticks++;
   assert.ok([...state.p, ...state.v, ...state.q, state.t].every(Number.isFinite));
   assert.ok(Math.abs(Math.hypot(...state.q) - 1) < 1e-8);
   if (!arrival && state.p[2] <= -distance) arrival = {tick: ticks, time: state.t, p: [...state.p]};
  }
 }
 return {state: JSON.parse(JSON.stringify(state)), ticks, arrival};
}
const rows = [];
for (const distance of [8, 16]) {
 const profiles = [Array(60).fill(1/60), Array(120).fill(1/120), Array(144).fill(1/144)];
 const runs = profiles.map(frames => run(distance, frames));
 assert.equal(runs[0].ticks, 500);
 for (const result of runs) {
  assert.deepEqual(result, runs[0]);
  assert.ok(result.arrival && result.arrival.p[1] > B.R);
 }
 assert.deepEqual(run(distance, profiles[0]), runs[0]);
 rows.push({distance, ticks: runs[0].ticks, arrival: runs[0].arrival,
             partitionedKernelEquivalent: true, repeatedExactly: true});
}
console.log(JSON.stringify({referenceSha256: hash, node: process.version,
 scope: 'Q physics kernel only; frame partition harness is not the game loop or rendering',
 rows}, null, 2));
