import {test} from 'node:test';
import assert from 'node:assert/strict';
import {initial,decide} from './decision.mjs';
const base={eye:[0,1.6,0],yaw:0,canReplant:false,ownBall:false,air:false};
const sensor=(p=[0,1.4,5],occluded=false)=>({p,occluded});
const h=()=>{let s=initial();return (opts={})=>{
 const x={...opts,actor:{...base,...opts.actor}};
 const before=JSON.stringify(x); const out=decide(s,x);
 assert.equal(JSON.stringify(x),before);s=out.state;return out.intent;
};};
const lock=(f,opts={sensor:sensor()})=>{for(let j=0;j<3;j++) f(opts);};
const rad=x=>x*Math.PI/180;
test('three visible ticks needed; sight loss immediate; private memory expires',()=>{
 const f=h();
 assert.equal(f({sensor:sensor()}).mode,'ready');
 assert.equal(f({sensor:sensor()}).mode,'ready');
 assert.equal(f({sensor:sensor()}).mode,'track');
 assert.equal(f({sensor:sensor(undefined,true)}).visibleBall,null);
 for(let j=0;j<24;j++)assert.equal(f().visibleBall,null);
 assert.equal(f().mode,'ready');
});
test('no auto tracking outside FOV, including true-but-hidden point changes',()=>{
 const a=h(),b=h();lock(a);lock(b);
 for(let j=0;j<40;j++) assert.deepEqual(a({sensor:sensor([7,1,0]),controls:{autonomous:true}}),
   b({sensor:sensor([-40,4,-2]),controls:{autonomous:true}}));
});
test('occluded in-FOV ball cannot steer',()=>{
 const a=h(),b=h();lock(a);lock(b);
 assert.deepEqual(a({sensor:sensor([1,1.4,5],true),controls:{autonomous:true}}),b({controls:{autonomous:true}}));
});
test('re-entry waits for a new uninterrupted sequence',()=>{
 const f=h();lock(f);f();f({sensor:sensor()});f();
 assert.equal(f({sensor:sensor()}).mode,'search');
 assert.equal(f({sensor:sensor()}).mode,'search');
 assert.equal(f({sensor:sensor()}).mode,'track');
});
test('actual observation beats previous read, never emits future position',()=>{
 const f=h();lock(f);const p=[-.6,.15,3];
 const r=f({sensor:sensor(p)});
 assert.equal(r.mode,'readLow');assert.deepEqual(r.visibleBall,p);
 assert.equal(r.pickupPoint,null);
});
test('20 degree glance requests no foot action even at free-contact tick',()=>{
 const r=h()({actor:{canReplant:true},controls:{yaw:rad(20)}});
 assert.equal(r.stepTurnYaw,null);assert.equal(r.turnPending,false);
 assert.ok(r.eyeYaw>r.headYaw && r.headYaw>0);
});
test('large glance queues but waits for replant; releases with feet available',()=>{
 const f=h(), controls={yaw:rad(75)};
 assert.equal(f({controls}).turnPending,true);
 assert.equal(f({controls}).stepTurnYaw,null);
 assert.equal(f({controls,actor:{canReplant:true,air:true}}).stepTurnYaw,null);
 assert.equal(f({controls,actor:{canReplant:true}}).stepTurnYaw,controls.yaw);
});
test('hysteresis resists 62 degree chatter then cancels on small difference',()=>{
 const f=h(), q=(yaw)=>f({controls:{yaw:rad(yaw)}});
 assert.equal(q(61).turnPending,false);assert.equal(q(63).turnPending,true);
 assert.equal(q(60).turnPending,true);assert.equal(q(25).turnPending,false);
});
test('yaw wrapping is symmetric across ±180, target turns by shortest difference',()=>{
 const r=h()({actor:{yaw:rad(179),canReplant:true},controls:{yaw:rad(-179)}});
 assert.equal(r.stepTurnYaw,null);assert.ok(r.headYaw>0 && r.headYaw<rad(3));
});
test('same viewport uses current camera gaze, not body direction',()=>{
 const f=h(), opts={sensor:sensor([5,1.5,0]),controls:{yaw:rad(90)}};
 lock(f,opts);assert.equal(f(opts).mode,'track');
});
test('looking far down affects detection; hidden ball not returned as debug draw',()=>{
 const f=h();const s=sensor([0,.1,1]);
 assert.equal(f({sensor:s}).visibleBall,null);
 assert.deepEqual(f({sensor:s,controls:{pitch:rad(-50)}}).visibleBall,s.p);
});
test('pickup needs visible ball, miss, input, and proximity; move cancels',()=>{
 const f=h(), s=sensor([0,.08,1]);
 const controls={pitch:rad(-50)};
 const q=(extras={})=>f({sensor:s,controls:{...controls,...extras},event:'miss'});
 q();q();assert.equal(q().mode,'locateLoose');
 assert.equal(q({pickup:true}).mode,'offerPickup');
 assert.equal(q().mode,'offerPickup');assert.equal(q({move:true}).pickupPoint,null);
 assert.equal(q().mode,'locateLoose');
 assert.equal(f({controls:{...controls,pickup:true},sensor:sensor([0,.08,4])}).pickupPoint,null);
});
test('no grant of ball ownership; holding never requests pickup',()=>{
 const f=h(), opts={sensor:sensor([0,.08,1]),controls:{pickup:true,pitch:rad(-50)},event:'miss'};
 lock(f,opts);assert.equal(f(opts).mode,'offerPickup');
 const r=f({...opts,actor:{ownBall:true}});assert.equal(r.mode,'hold');assert.equal(r.pickupPoint,null);
 assert.ok(!Object.hasOwn(r,'ownBall'));
});
test('recovery blocks moving intent and does not reveal hidden grounder',()=>{
 const r=h()({actor:{controllable:false,canReplant:true},controls:{yaw:rad(80),pickup:true},event:'miss',sensor:sensor()});
 assert.equal(r.mode,'recover');assert.equal(r.stepTurnYaw,null);assert.equal(r.visibleBall,null);
});
test('separating visibility and confidence keeps a single-frame visible ball visible',()=>{
 const r=h()({sensor:sensor()});assert.ok(r.visibleBall);assert.equal(r.mode,'ready');
});
test('negative-control: a line-of-sight checker rejects a deliberately leaky cone-blind mutant',()=>{
 const f=h();
 const x={sensor:sensor([0,1.4,6]),controls:{yaw:rad(120)}};
 const guard=r=>assert.equal(r.visibleBall,null);
 guard(f(x));assert.throws(()=>guard({...f(x),visibleBall:x.sensor.p}));
});
test('same inputs reproduce exactly; both signs of turning request are supported',()=>{
 const run=()=>[-86,-20,0,20,86].map(yaw=>h()({actor:{canReplant:true},controls:{yaw:rad(yaw)}}));
 const r=run();assert.deepEqual(r,run());assert.equal(r[0].stepTurnYaw,rad(-86));
 assert.equal(r[1].stepTurnYaw,null);assert.equal(r[4].stepTurnYaw,rad(86));
});
test('next flight drops previous miss attribution',()=>{
 const f=h();assert.equal(f({event:'miss'}).mode,'search');
 assert.equal(f({event:'newFlight'}).mode,'ready');
});
test('low airborne reading remains distinct from ground pickup',()=>{
 const f=h(), opts={event:'miss',sensor:sensor([0,.42,1]),controls:{pitch:rad(-50),pickup:true}};
 lock(f,opts);assert.equal(f(opts).pickupPoint,null);
 assert.equal(f({...opts,event:'newFlight'}).mode,'ready');
 const {event,...next}=opts; f(next); assert.equal(f(next).mode,'readLow');
});
test('seeded 8192-step sweep: hidden world changes have zero downstream effect',()=>{
 const a=h(),b=h();let sk=29753;
 const rand=()=>{sk=(Math.imul(1664525,sk)+1013904223)>>>0;return sk/2**32;};
 for(let j=0;j<8192;j++){
  const yaw=rad(rand()*360-180), pitch=rad(rand()*140-70);
  const actor={canReplant:rand()>.5,air:rand()>.85,ownBall:rand()>.95};
  const controls={yaw,pitch,autonomous:rand()>.5,pickup:rand()>.5,move:rand()>.85};
  const event=j%101===0?'miss':j%109===0?'newFlight':null;
  const x={actor,controls,event};
  const position=[Math.sin(yaw)*3,1.6+3*Math.tan(pitch),Math.cos(yaw)*3];
  const hidden=rand()>.35;
  const ar=a({...x,sensor:hidden?sensor([rand(),rand(),rand()],true):sensor(position)});
  const br=b({...x,sensor:hidden?null:sensor(position)});
  assert.deepEqual(ar,br,`tick ${j}`);
  if(ar.stepTurnYaw!==null)assert.ok(actor.canReplant && !actor.air);
  if(ar.pickupPoint)assert.ok(!actor.ownBall && !controls.move && ar.visibleBall);
 }
});
test('a new flight clears hidden old position and does not snap the head',()=>{
 const f=h(), visible={sensor:sensor([2,1.4,5]),controls:{autonomous:true}};
 lock(f,visible);const before=f(visible);
 const r=f({...visible,event:'newFlight',sensor:sensor([-1,1.4,5],true)});
 assert.equal(r.visibleBall,null);assert.equal(r.mode,'ready');
 assert.ok(Math.abs(r.headYaw-before.headYaw)<=rad(320)/60+1e-9);
});
test('a visible new flight displays immediately but starts at observation one',()=>{
 const f=h();lock(f);const opts={sensor:sensor([-1,1.4,5])};
 const r=f({...opts,event:'newFlight'});assert.deepEqual(r.visibleBall,opts.sensor.p);
 assert.equal(r.mode,'ready');assert.equal(f(opts).mode,'ready');assert.equal(f(opts).mode,'track');
});
