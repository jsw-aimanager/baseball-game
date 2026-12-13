'use strict';
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const project=process.argv[2]||'../grip-night/candidate-v5';
global.window=global;
for(const f of ['olb3-force.html.part','physics.html.part']) vm.runInThisContext(fs.readFileSync(path.join(project,'vendor',f),'utf8').replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=BallPhysics, sweep=JSON.parse(fs.readFileSync('ssw-model-sweep.json'));
const v=[0,0,-40.2336],w=[0,-40*Math.PI,0],air={angularVelocity:w,drag:.35,seam:.08,seamOn:true,seamExperiment:true,seamHeightMm:.889,wind:[0,0,0],useOLB3:true};
const period=.05;
const chosen=[0,36,69,113,176];
const result=chosen.map(i=>{
 const q=sweep.samples.find(r=>r.i===i&&r.h===.889).q;let avg=[0,0,0],maxX=0; const N=2048;
 for(let j=0;j<N;j++){
  const {seam}=P.forces(v,P.advance(q,w,period*(j+.5)/N),air);
  avg=P.add(avg,P.scale(seam,1/N)); maxX=Math.max(maxX,Math.abs(seam[0]));
 }
 assert.ok(Math.abs(avg[0])<1e-12);return {i,q,meanX_N:avg[0],meanUp_N:avg[1],maxInstantAbsX_N:maxX};
});
fs.writeFileSync('phase-cycle-check.json',JSON.stringify({v,w,period,pointsPerRotation:2048,result},null,2)+'\n');
console.log(result.map(r=>[r.i,r.meanX_N,r.meanUp_N,r.maxInstantAbsX_N]));
