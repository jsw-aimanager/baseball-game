'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
vm.runInThisContext(fs.readFileSync(process.argv[2]||'../ssw-engine/separation.js','utf8'));
const R=.2286/(2*Math.PI), U=30;
const data=fs.readFileSync('delft-smooth.csv','utf8').trim().split('\n').slice(1).map(s=>{
 const [rpm,top,bot,sd1,sd2,role]=s.split(',');return {rpm:+rpm,angles:[+top,+bot],sd:[+sd1,+sd2],role};
});
function base(rpm) {
 const z=SSWSeparation.evaluate({v:[0,0,-U],w:[rpm*2*Math.PI/60,0,0],q:[0,0,0,1],R,h:.8,samples:[[0,1,0]],details:true});
 return [z.rows[0].baselineDeg,z.rows[12].baselineDeg];
}
const ref=base(0), target0=data[0].angles;
// Delta-based scoring removes apparatus-specific zero-RPM top/bottom offsets.
const rows=data.slice(1).map(x=>({...x,sv:R*x.rpm*Math.PI/30/U,oldDelta:base(x.rpm).map((a,j)=>a-ref[j]),targetDelta:x.angles.map((a,j)=>a-target0[j])}));
const t=rows.filter(x=>x.role==='train');
// Orthogonal even/odd fit: split mean separation from left-right response rather than two unrelated side coefficients.
const sq=x=>x*x;
const odd=t.reduce((a,x)=>a+x.sv*.5*(x.targetDelta[1]-x.targetDelta[0]),0)/t.reduce((a,x)=>a+sq(x.sv),0);
const even=t.reduce((a,x)=>a+sq(x.sv)*.5*(x.targetDelta[1]+x.targetDelta[0]),0)/t.reduce((a,x)=>a+x.sv**4,0);
for(const x of rows)x.candidateDelta=[-1,1].map(s=>even*sq(x.sv)+s*odd*x.sv);
function score(field,role) {
 const errors=rows.filter(x=>x.role===role).flatMap(x=>x[field].map((y,i)=>y-x.targetDelta[i]));
 return {rmse:Math.sqrt(errors.reduce((a,e)=>a+sq(e),0)/errors.length),max:Math.max(...errors.map(Math.abs)),n:errors.length};
}
const a=score('oldDelta','holdout'),b=score('candidateDelta','holdout');
assert.equal(a.n,6);assert.ok(Number.isFinite(b.rmse));
console.log(JSON.stringify({conditions:{U,R,Re:2*R*U/1.5e-5,referenceDeg:target0,baselinePredictedAtZero:ref},acceptance:{holdoutRmseLimitDeg:3,holdoutMaxLimitDeg:5,absoluteOrientationNotValidated:true},old:a,candidate:b,candidatePass:b.rmse<=3&&b.max<=5,fit:{odd,even},rows},null,2));
