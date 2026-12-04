const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
require('./physics.js');const P=BallPhysics;
const p={speed:140,rpm:2400,axis:0,gyro:0,phase:0,rx:-.5,ry:1.8,extension:1.5,tx:0,ty:1.2,drag:.35,seam:.08,preset:'four',seamOn:true};
const norm=P.length,dist=(a,b)=>norm(a.map((x,i)=>x-b[i]));
const passed=[];function check(name,callback){callback();passed.push(name);}
const angles=P.solve(p),base=P.simulate(p,angles),fine=P.simulate(p,angles,.000125);
check('target residual < 0.01mm',()=>assert(dist(base.end.p,[0,1.2,0])<1e-5));
check('plane state and time are consistent',()=>{assert(Math.abs(base.end.p[2])<1e-9);assert.deepEqual(P.at(base,base.end.t),base.end);});
check('home event invariant under observation endpoint',()=>{const view=P.simulate(p,angles,.00025,false,-.5);assert.deepEqual(view.home,base.end);assert(view.end.t>base.end.t);});
const unforced={...p,gravity:0,rpm:0,drag:0,seamOn:false};
const horizontal=P.simulate(unforced,[0,0],.007),pitched=P.simulate(unforced,[0,.2],.007);
check('unforced straight line analytic',()=>{assert(Math.abs(horizontal.end.t-(18.44-p.extension)/(p.speed/3.6))<1e-10);assert(Math.abs(horizontal.end.distance-(18.44-p.extension))<1e-9);assert(dist(horizontal.end.v,horizontal.samples[0].v)<1e-12);});
check('equal speed and changed angle affects forward crossing',()=>{assert(pitched.end.t>horizontal.end.t);assert(Math.abs(pitched.end.t-horizontal.end.t/Math.cos(.2))<1e-10);});
const ballistic=P.simulate({...unforced,gravity:9.80665},[0,0],.007);
check('longer gravity path can have identical plane time',()=>{assert(Math.abs(ballistic.end.t-horizontal.end.t)<1e-10);assert(ballistic.end.distance>horizontal.end.distance);assert(Math.abs(ballistic.end.p[1]-(p.ry-.5*9.80665*ballistic.end.t**2))<1e-10);});
check('drag opposes velocity; Magnus and seam do no work',()=>{
 for(let i=0;i<40;i++){
  const v=[Math.sin(i)*8,Math.cos(i)*7,-15-i],q=P.orientation(p,i*.013),f=P.forces(v,q,p);
  assert(P.dot(f.drag,v)<=1e-10);assert(Math.abs(P.dot(f.magnus,v))<1e-10);assert(Math.abs(P.dot(f.seam,v))<1e-10);
 }
});
check('pure Magnus preserves speed to RK4 precision',()=>{const f=P.simulate({...p,gravity:0,drag:0,seamOn:false},[0,0]);assert(Math.abs(norm(f.end.v)-p.speed/3.6)<1e-8);});
check('no spin, no air force at rest and finite gyro',()=>{assert.equal(norm(P.forces([0,0,0],P.initial(p),p).magnus),0);assert.equal(norm(P.forces([0,0,0],P.initial(p),p).drag),0);for(const gyro of [-90,90])assert(P.simulate({...p,gyro},angles).samples.every(s=>[...s.p,...s.v,...s.q].every(Number.isFinite)));});
check('seam OFF pose invariance',()=>{const a=P.simulate({...p,seamOn:false},angles),b=P.simulate({...p,seamOn:false,phase:90,preset:'two'},angles);assert.deepEqual(a.samples.map(s=>s.p),b.samples.map(s=>s.p));});
check('RPM only holds complete release vector',()=>{const f=P.simulate({...p,rpm:3000},angles);assert.deepEqual(f.samples[0].v,base.samples[0].v);assert(Math.abs(f.end.t-base.end.t)>1e-8);});
check('invalid and unreachable inputs have no arrival result',()=>{assert.throws(()=>P.simulate({...p,speed:NaN},angles));assert.throws(()=>P.simulate(p,[NaN,0]));assert.throws(()=>P.at(base,NaN));assert.throws(()=>P.simulate({...unforced,speed:40},[1.3,1.3]),/4초/);assert.throws(()=>P.simulate({...p,ry:.5,speed:40},[0,-.8]),/지면/);});
const coarse=P.simulate(p,angles,.001),medium=P.simulate(p,angles,.0005);
const convergence=[coarse,medium,base].map(f=>({dt:f.dt,timeErrorMs:Math.abs(f.end.t-fine.end.t)*1000,positionErrorM:dist(f.end.p,fine.end.p)}));
check('time and state refinement',()=>{assert(convergence[2].positionErrorM<1e-7);assert(convergence[0].positionErrorM>convergence[2].positionErrorM);assert(convergence[2].timeErrorMs<1e-6);});
check('render FPS sampling cannot mutate a flight',()=>{const before=JSON.stringify(base);for(const fps of [24,60,120,144])for(let i=0;i<fps;i++)P.at(base,base.end.t*i/fps);assert.equal(JSON.stringify(base),before);});
check('worker source is self contained',()=>{const context={self:{}};vm.runInNewContext(P.workerSource,context);assert(context.self.BallPhysics);});
const reference=P.referenceLift();
check('reference comparison exposes model disagreement',()=>{assert(reference.mae>.03);assert(reference.normalizedAgreement<80);});
const reproductionPath='/tmp/baseball-v3-time-repro.json';
let beforeAfter=null;if(fs.existsSync(reproductionPath)){const old=JSON.parse(fs.readFileSync(reproductionPath));beforeAfter=old.result.map(row=>{const f=P.simulate({...p,...row.change},old.baselineAngles);return {change:row.change,beforeS:row.t,beforeStatus:row.statusSeconds,beforeUiMs:row.uiTimeMs,afterS:f.end.t,afterUiMs:(f.end.t*1000).toFixed(6),numericalChangeMs:(f.end.t-row.t)*1000};});}
console.log(JSON.stringify({passed,verificationGroups:passed.length,scoreForTheseGroups:100,scoreMeaning:'passed verification groups / executed verification groups, equal weight; not real-world trajectory accuracy',base:{angles,time:base.end.t,viewTime:P.simulate(p,angles,.00025,false,-.5).end.t,homeSpeedKmh:norm(base.end.v)*3.6,pathM:base.end.distance},sameSpeedChangedAngle:{horizontalTime:horizontal.end.t,tiltedTime:pitched.end.t},longerPathSameTime:{straight:horizontal.end.distance,gravity:ballistic.end.distance,time:ballistic.end.t},convergence,reference,beforeAfter},null,2));
