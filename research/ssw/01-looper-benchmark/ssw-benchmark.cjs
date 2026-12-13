/* Offline sweep of the exact published flight integration and force kernel.
   No browser, network or AI/API tokens needed to rerun. Raw columns use SI unless named. */
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto'),path=require('node:path');
const project=process.argv[2]||'../lab-cfd-grips',read=f=>fs.readFileSync(path.join(project,f),'utf8');
const hash=s=>crypto.createHash('sha256').update(s).digest('hex');
global.window=global;
for(const f of ['vendor/olb3-force.html.part','vendor/physics.html.part'])vm.runInThisContext(read(f).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics, V=(x,y,z)=>[x,y,z], RAD=Math.PI/180;
const flight=read('flight.js'), integ=flight.slice(flight.indexOf('function integrate('),flight.indexOf('function atTime('));
const integrate=new Function('P',integ+'\nreturn integrate')(P);
const RAD0=Math.PI/180, speed=90*.44704, rpm=1200, dist=55*.3048, elevation=-1.5;
const state={t:0,distance:0,p:[0,1.8,0],v:[0,speed*Math.sin(elevation*RAD0),-speed*Math.cos(elevation*RAD0)],q:[0,0,0,1]};
const w=[0,-rpm*2*Math.PI/60,0]; // ω×v points +X; matches published positive Magnus direction.
const input={opts:{launchTgt:dist},state,w,air:{angularVelocity:w,drag:.35,seam:.08,seamOn:true,wind:[0,0,0],ground:false,useOLB3:true,seamExperiment:true,seamHeightMm:.889}};
const flightAt=(q,h,dt,enabled=true)=>integrate({...input,state:{...state,q},air:{...input.air,seamHeightMm:h,seamOn:enabled}},false,dt);
const off=flightAt(state.q,.889,.0005,false),zero=flightAt(state.q,0,.0005);
assert.deepEqual(off.arr,zero.arr);
assert.equal(off.event,'plane');assert.ok(off.end.p[0]>0);
const samples=[];
for(let i=0;i<192;i++){
 // Uniform rotation sampling (Shoemake map, deterministic irrational phase progression).
 const u=(i+.5)/192,a=2*Math.PI*((i*.61803398875)%1),b=2*Math.PI*((i*.41421356237)%1);
 const q=[Math.sqrt(1-u)*Math.sin(a),Math.sqrt(1-u)*Math.cos(a),Math.sqrt(u)*Math.sin(b),Math.sqrt(u)*Math.cos(b)];
 assert.ok(Math.abs(Math.hypot(...q)-1)<1e-12);
 for(const h of [.6604,.889]){
  const f=flightAt(q,h,.0005);
  assert.equal(f.event,'plane');
  samples.push({i,h,q,x:1000*(f.end.p[0]-off.end.p[0]),up:1000*(f.end.p[1]-off.end.p[1]),t:f.end.t});
 }
}
const ranges=[];
for(const h of [.6604,.889]){
 const group=samples.filter(x=>x.h===h);
 const edges={};const check=[];
 for(const k of ['x','up']){
  const rs=group.slice().sort((a,b)=>a[k]-b[k]);edges[k]={min:rs[0][k],max:rs.at(-1)[k],span:rs.at(-1)[k]-rs[0][k]};
  for(const g of [rs[0],rs.at(-1)]){
   const fine=flightAt(g.q,h,.00025),base=flightAt(state.q,h,.00025,false);
   check.push({i:g.i,k,absErrorMm:Math.abs(g[k]-1000*(fine.end.p[k==='x'?0:1]-base.end.p[k==='x'?0:1]))});
  }
 }
 ranges.push({h,edges,convergenceMaxMm:Math.max(...check.map(x=>x.absErrorMm)),check});
}
const out={conditions:{speedMps:speed,rpm,dist,elevation,release:state.p,axis:w,ball:'OLB3 sample geometry, not 2019 ball',height:[.6604,.889],fit:false},source:{flight:hash(flight),physics:hash(read('vendor/physics.html.part')),seam:hash(read('vendor/olb3-force.html.part'))},controls:{zeroHeightIdentical:true,reachesPlane:samples.length},ranges,samples};
fs.writeFileSync('ssw-model-sweep.json',JSON.stringify(out,null,2)+'\n');
console.log(JSON.stringify(ranges,null,2));
