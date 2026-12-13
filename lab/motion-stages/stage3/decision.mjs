// Stage 3 owns intent only. Axes: Y up, yaw=0 points along +Z, radians/metres/seconds.
const RAD = Math.PI / 180;
export const wrap = x => Math.atan2(Math.sin(x), Math.cos(x));
export const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
export const TUNING = Object.freeze({
  halfFovH: 48 * RAD, halfFovV: 33 * RAD,
  reacquireTicks: 3, turnEnter: 62 * RAD, turnExit: 26 * RAD,
  headLimit: 48 * RAD, eyeLimit: 18 * RAD, headRate: 320 * RAD,
  memorySeconds: 0.38,
  pickupOfferMeters: 1.1, nearGroundMeters: 0.22, lowReadMeters: 0.6,
});
export const initial = () => ({
  tick: 0, streak: 0, track: null, last: null, head: 0, headPitch: 0,
  turn: false, pickup: false, missed: false,
});
export function angles(eye, p) {
  const [x,y,z] = p.map((v,i) => v - eye[i]);
  return [Math.atan2(x,z),Math.atan2(y,Math.hypot(x,z))];
}
function visible(sensor, eye, yaw, pitch) {
  if (!sensor || sensor.occluded || !Array.isArray(sensor.p) ||
      sensor.p.length !== 3 || !sensor.p.every(Number.isFinite)) return false;
  const [a,b] = angles(eye, sensor.p);
  return Math.abs(wrap(a-yaw)) <= TUNING.halfFovH && Math.abs(b-pitch) <= TUNING.halfFovV;
}
// Sensor is one current sample (+ occlusion), never known trajectory or future collision.
// Actor pose/contact is read-only. 'canReplant' comes from the locomotion owner.
export function decide(previous, input) {
  const t = TUNING, dt = 1/60, tick = previous.tick+1;
  const {actor, controls = {}, sensor = null, event = null} = input;
  const {eye, yaw, canReplant, ownBall, air, controllable = true} = actor;
  const detection = visible(sensor,eye,controls.yaw ?? yaw,controls.pitch ?? 0);
  const newFlight = event === 'newFlight';
  const streak = detection ? (newFlight ? 0 : previous.streak)+1 : 0;
  const tracking = detection && ((!newFlight && previous.track !== null) || streak >= t.reacquireTicks);
  const sample = tracking ? sensor.p.slice() : null;
  const last = tracking ? {p:sample, tick} : newFlight ? null : previous.last;
  const fresh = !!last && (tick-last.tick)*dt <= t.memorySeconds;
  // Last location can serve as a private search reference; it never moves or renders the ball.
  const missed = ownBall || event === 'newFlight' ? false : event === 'miss' || previous.missed;
  const moving = !!controls.move;
  const ground = tracking && sample[1] <= t.nearGroundMeters;
  const distance = tracking ? Math.hypot(sample[0]-eye[0],sample[2]-eye[2]) : Infinity;
  const pickup = controllable && !ownBall && missed && !moving && tracking && ground &&
    distance<=t.pickupOfferMeters && (previous.pickup || !!controls.pickup);
  const target = controls.autonomous
    ? tracking ? angles(eye,sample) : fresh ? angles(eye,last.p) : [yaw,0]
    : [controls.yaw ?? yaw, controls.pitch ?? 0];
  const err = wrap(target[0]-yaw);
  const headGoal = clamp(err,-t.headLimit,t.headLimit);
  const head = previous.head + clamp(headGoal-previous.head,-t.headRate*dt,t.headRate*dt);
  const pitchGoal = clamp(target[1],-t.headLimit,t.headLimit);
  const headPitch = previous.headPitch + clamp(pitchGoal-previous.headPitch,-t.headRate*dt,t.headRate*dt);
  const turn = controllable && (previous.turn ? Math.abs(err)>t.turnExit : Math.abs(err)>=t.turnEnter);
  const stepTurn = turn && canReplant && !air && !pickup;
  const mode = !controllable ? 'recover' : ownBall ? 'hold' : pickup ? 'offerPickup' :
    missed ? (tracking ? 'locateLoose' : 'search') : tracking ? (sample[1] <= t.lowReadMeters ? 'readLow' : 'track') :
    fresh ? 'search' : 'ready';
  return {
    state:{tick,streak,track:sample,last:fresh ? last : null,head,headPitch,turn,pickup,missed},
    intent:{
      mode, detection, visibleBall:detection ? sensor.p.slice() : null,
      headYaw:head, headPitch, eyeYaw:clamp(err-head,-t.eyeLimit,t.eyeLimit),
      eyePitch:clamp(target[1]-headPitch,-t.eyeLimit,t.eyeLimit),
      turnPending:turn, stepTurnYaw:stepTurn ? target[0] : null,
      pickupPoint:pickup ? sample : null,
    },
  };
}
