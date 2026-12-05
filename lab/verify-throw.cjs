const assert=require('node:assert/strict');require('./physics.js');require('./throw-physics.js');const P=BallPhysics,T=ThrowPhysics;
const p={speed:140,rpm:2400,axis:0,gyro:0,phase:0,rx:-.5,ry:1.8,extension:1.5,tx:0,ty:1.2,drag:.35,seam:.08,seamOn:true,preset:'four'},aim={yaw:0,pitch:.025};
P.solve=()=>{throw Error('must never solve throwing aim')};
const make=(phase,a=aim,strength=.85)=>T.release(p,a,strength,1000,1000+phase*420);
const rows=[.3,.5,.75].map(phase=>{const s=make(phase),f=T.run(s);assert.deepEqual(s.initial.p,T.pose(phase,aim).hand);assert.deepEqual(f.samples[0].v,s.initial.v);return {phase,speedKmh:P.length(s.initial.v)*3.6,velocity:s.initial.v,position:s.initial.p,reason:f.reason,time:f.end.t,end:f.end.p};});
assert(rows[1].speedKmh>rows[0].speedKmh&&rows[1].speedKmh>rows[2].speedKmh);assert.notDeepEqual(rows[0].end,rows[1].end);assert.notDeepEqual(rows[1].end,rows[2].end);
assert.throws(()=>make(.1));assert.throws(()=>make(1.1));
const s=make(.5),f=T.run(s);assert.deepEqual(T.run(make(.5)),f);
assert(Number.isFinite(f.arrival)&&f.arrival<f.end.t);assert(f.contact[2]<=1e-8);
assert(f.samples.some(sample=>sample.p[1]<=P.R+1e-8));
assert(f.samples.some((sample,i)=>i>0&&f.samples[i-1].v[1]<-.1&&sample.v[1]>.1));
assert(f.end.v.every(Number.isFinite));
const wall=T.run({...s,initial:{...s.initial,p:[1.99,1.8,2],v:[10,0,0]}});
assert(wall.samples.some((sample,i)=>i>0&&wall.samples[i-1].v[0]>0&&sample.v[0]<0));
for(const fps of [24,60,120]){const runner=T.runner(s);for(let t=1/fps;t<4;t+=1/fps)runner.tick(t);assert.deepEqual(runner.tick(4).end,f.end);}
const weak=make(.5,aim,.4),side=make(.5,{yaw:.2,pitch:.025});assert(P.length(weak.initial.v)<P.length(s.initial.v));assert.notDeepEqual(T.run(side).end.p,f.end.p);
const q=s.initial.q;assert(Math.abs(Math.hypot(...q)-1)<1e-12);assert(P.length(P.add(P.spin(s.params),P.scale(s.angularVelocity,-1)))<1e-10);
const epsilon=1e-5,phase=.5,a=T.pose(phase-epsilon,aim),b=T.pose(phase+epsilon,aim),derivative=P.scale(P.add(b.hand,P.scale(a.hand,-1)),1/(2*epsilon*.42));assert(P.length(P.add(derivative,P.scale(T.pose(phase,aim).velocity,-1)))<1e-6);
console.log(JSON.stringify({deterministic:true,noSolveOrRandom:true,FPS:[24,60,120],earlyAndLateCancellation:true,poseDerivative:true,rows,weakSpeedKmh:P.length(weak.initial.v)*3.6,sideEnd:T.run(side).end.p},null,2));
