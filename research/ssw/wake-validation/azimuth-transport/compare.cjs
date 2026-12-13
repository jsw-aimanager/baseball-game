'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const dir=process.argv[2] || __dirname+'/../../02-separation-model/model';
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
global.window=global;
for(const name of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
  vm.runInThisContext(read(name).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics;
require('./azimuth.cjs');
const q0=[0,0,0,1], V=[0,0,-30], rate=1200*2*Math.PI/60;
const magnitude=a=>Math.hypot(...a);
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const rms=a=>Math.sqrt(mean(a.map(x=>x*x)));
const cases={still:[0,0,0],gyroAlong:[0,0,-rate],gyroAgainst:[0,0,rate],yPlus:[0,rate,0],yMinus:[0,-rate,0]};
function compare(w,q,n,eta){
 const p={angularVelocity:w,wind:[0,0,0],sswMode:'separation',seamOn:true,
   seamExperiment:true,seamHeightMm:.722,useOLB3:true,sswSectors:n,drag:.35};
 const old=P.forces(V,q,p),off=P.forces(V,q,{...p,seamOn:false});
 const args={v:V,w,q,h:p.seamHeightMm,samples:global.OLB3ForceSamples,sectors:n,entrainment:eta};
 const proposed=AzimuthSeparation.evaluate(args).force;
 const before=old.total[0]-off.total[0], after=proposed[0];
 assert.ok(Math.abs(before-old.seam[0])<1e-12);
 if(eta===0 || magnitude(w)===0) assert.ok(Math.abs(after-before)<1e-12);
 assert.equal(magnitude(AzimuthSeparation.evaluate({...args,h:0}).force),0);
 return {before,after,delta:after-before,magnus:off.magnus[0]};
}
// Cross-check signed transport by integrating the actual wall projection.
for(const w of Object.values(cases)){
 const e=[0,0,-1], t=[.6,.8,0], az=P.cross(e,t);
 const a=.55, b=1.93, step=(b-a)/8192;
 let numeric=0;
 for(let j=0;j<8192;j++){
  const th=a+(j+.5)*step;
  const r=P.scale(P.add(P.scale(e,Math.cos(th)),P.scale(t,Math.sin(th))),P.R);
  numeric+=P.dot(P.cross(w,r),az)*step/(30*Math.sin(th));
 }
 const expected=P.R/30*(P.dot(w,e)*(b-a)-P.dot(w,t)*Math.log(Math.sin(b)/Math.sin(a)));
 assert.ok(Math.abs(numeric-expected)<1e-8);
}
console.log('case,sectors,phases,eta,magnus_x_N,old_x0_N,new_x0_N,delta_x0_N,old_mean_N,new_mean_N,old_rms_N,new_rms_N,delta_rms_N,max_abs_delta_N');
for(const [n,count,eta] of [[24,360,.5],[48,360,.5],[96,720,.5],[48,360,0],[48,360,.25],[48,360,1]]){
 for(const [label,w] of Object.entries(cases)){
  const series=Array.from({length:magnitude(w)?count:1},(_,i)=>
   compare(w,P.advance(q0,w,2*Math.PI*i/(count*rate)),n,eta));
  const a=series.map(s=>s.before), b=series.map(s=>s.after), d=series.map(s=>s.delta);
  if(label.startsWith('gyro')){
   assert.ok(Math.abs(mean(a))<1e-10 && Math.abs(mean(b))<1e-10);
   assert.equal(Math.abs(series[0].magnus),0);
  }
  console.log([label,n,series.length,eta,...[series[0].magnus,a[0],b[0],d[0],mean(a),mean(b),
    rms(a),rms(b),rms(d),Math.max(...d.map(Math.abs))].map(x=>x.toFixed(9))].join(','));
 }
}
