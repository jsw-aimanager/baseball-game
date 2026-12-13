const fs=require('fs'),vm=require('vm'),assert=require('assert').strict;
global.window=global;
for(const f of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])vm.runInThisContext(fs.readFileSync(f,'utf8').replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const B=BallPhysics, speed=[15,28,40,55], spins=[0,70,900,1800,3400,5000],wind=[1,0,-1];
let data={n:0,maxAxialRatio:null,minAxialRatio:null,nonPassiveDefaultCd:0,nonPassiveZeroCd:0,maxOrthogonalForceN:0};
for(const km of speed)for(const rpm of spins)for(const gyro of [0,.7,1.57])for(const ang of [0,.15,1,2])for(const h of [0,.66,1.4]){
 const w=[0,-rpm*Math.cos(gyro)*Math.PI/30,rpm*Math.sin(gyro)*Math.PI/30], q=[0,Math.sin(ang/2),0,Math.cos(ang/2)];
 const v=[.6,0,-km], rel=B.add(v,B.scale(wind,-1));
 const opts={angularVelocity:w,wind,drag:.35,seam:.08,seamOn:true,sswMode:'separation',useOLB3:true,seamExperiment:true,seamHeightMm:h};
 const f=B.forces(v,q,opts);const axial=B.dot(f.seam,B.unit(rel)), fr=B.dot(f.drag,B.unit(rel));
 assert(f.total.every(Number.isFinite));if(h===0)assert(f.seam.every(x=>x===0));
 data.n++;
 if(axial+fr>1e-12)data.nonPassiveDefaultCd++;
 const z=B.forces(v,q,{...opts,drag:0});if(B.dot(z.seam,B.unit(rel))>1e-12)data.nonPassiveZeroCd++;
 data.maxAxialRatio=Math.max(data.maxAxialRatio??-Infinity,axial/-fr);
 data.minAxialRatio=Math.min(data.minAxialRatio??Infinity,axial/-fr);
 data.maxOrthogonalForceN=Math.max(data.maxOrthogonalForceN,B.length(B.add(f.seam,B.scale(B.unit(rel),-axial))));
}
assert.equal(data.nonPassiveDefaultCd,0);assert.equal(data.nonPassiveZeroCd,0);
fs.writeFileSync('regime-check.json',JSON.stringify(data,null,2)+'\n');console.log(data);
