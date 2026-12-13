'use strict';
/* A baseline-only sensitivity experiment. No endpoint is fed into the force model. */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=process.argv[2]||'../ssw-engine', read=f=>fs.readFileSync(path.join(src,f),'utf8');
global.window=global;
for (const f of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
 vm.runInThisContext(read(f).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics;
const code=read('flight.js');
const run=new Function('P',code.slice(code.indexOf('function integrate('),code.indexOf('function atTime('))+'\nreturn integrate')(P);
const mph=90, speed=mph*.44704, range=55*.3048, R=.0366, rho=1.225;
const d=Math.PI/180,w=[0,-1200*Math.PI/30,0], p=[0,1.8,0], q=[0,0,0,1];
function simulate(yaw,pitch,axis=w,dt=.0005){
 const a=yaw*d,b=pitch*d;
 const v=[speed*Math.cos(b)*Math.sin(a),speed*Math.sin(b),-speed*Math.cos(b)*Math.cos(a)];
 const f=run({opts:{launchTgt:range},state:{t:0,distance:0,p,v,q},w:axis,
 air:{angularVelocity:axis,drag:.35,seam:.08,seamOn:false,wind:[0,0,0],ground:false}},false,dt);
 assert.equal(f.event,'plane');
 return [...f.end.p.slice(0,2),f.end.t];
}
const base=simulate(0,-1.5);
const pairs=[[[.1,-1.5],[-.1,-1.5]], [[0,-1.4],[0,-1.6]]];
function jacobian(dt){
 return pairs.map(([x,y])=>{const a=simulate(...x,w,dt),b=simulate(...y,w,dt);return a.slice(0,2).map((v,j)=>(v-b[j])/.2)});
}
const J=jacobian(.0005), fine=jacobian(.00025);
assert.ok(Math.max(...J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-fine[i][j]))))<.001);
const [[a,c],[b,e]]=J, det=a*e-b*c;
const lines=fs.readFileSync(process.argv[3]||'../ssw-pass/looper-plot-means.csv','utf8').trim().split(/\r?\n/).slice(1)
 .map(l=>{const [loop,h,,,x,y]=l.split(',');return {loop,h:+h,x:+x/1000,y:+y/1000};});
const results=[.6604,.889].map(h=>{
 const down=lines.find(r=>r.h===h&&r.loop==='하단'),up=lines.find(r=>r.h===h&&r.loop==='상단');
 const x=down.x-up.x,y=down.y-up.y, yaw=(e*x-b*y)/det,pitch=(-c*x+a*y)/det;
 const predict=simulate(yaw/2,-1.5+pitch/2).map((v,i)=>v-simulate(-yaw/2,-1.5-pitch/2)[i]);
 // Constant acceleration over model flight time, only a scale estimate, not recovered actual force.
 const acc=[x,y].map(v=>2*v/base[2]**2), force=acc.map(v=>.145*v), coeff=force.map(v=>v/(.5*rho*speed**2*Math.PI*R**2));
 return {h, referenceDeltaMm:[x,y].map(v=>v*1000), yawPitchEquivDeg:[yaw,pitch], finiteDifferencePredictionErrorMm:1000*Math.hypot(predict[0]-x,predict[1]-y), constantAccelEqMps2:acc,constantForceEqN:force,constantCoeffEqUsingReleaseQ:coeff};
});
console.log(JSON.stringify({input:{mph,range,rpm:1200,elevationDeg:-1.5,off:true,dt:.0005},flightTimeS:base[2],jacobianColumnsMPerDeg:J,dtConvergenceMPerDeg:Math.max(...J.flatMap((r,i)=>r.map((v,j)=>Math.abs(v-fine[i][j])))),results},null,2));
