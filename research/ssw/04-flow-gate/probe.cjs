'use strict';
const fs=require('node:fs'), vm=require('node:vm'), a=require('node:assert/strict');
vm.runInThisContext(fs.readFileSync(process.argv[2]||'ssw-engine/separation.js','utf8'));
const R=.0366, nu=1.5e-5, rad=Math.PI/180;
const mark=(angle,side=1)=>[0,side*Math.sin(angle*rad),-Math.cos(angle*rad)];
function probe(re,rpm,h,up,down){
  const v=[0,0,-re*nu/(2*R)], w=[rpm*Math.PI/30,0,0], q=[0,0,0,1];
  const samples=[mark(up===null?1:up),mark(down===null?1:down)];
  // At theta = 1 degree the angular taper is exactly zero. Fixed two-point count across ablations.
  const {rows,force}=SSWSeparation.evaluate({v,w,q,h,R,samples,sectors:24,details:true});
  return {front:rows[0],opposite:rows[12],force};
}
const cases=[];
for(const re of [120000,180000,196340,224000])for(const rpm of [0,1200,2300])for(const h of [.6604,.889])for(const up of [null,30,48,67])for(const down of [90,98,111,120,124.0001,128,135]){
 const bare=probe(re,rpm,h,up,null),both=probe(re,rpm,h,up,down);
 const within5=Math.abs(both.front.thetaDeg-down)<=5, directShed=both.front.shed-bare.front.shed;
 if(down>=124.0001)a.equal(directShed,0);
 cases.push({re,rpm,h,up,down,sep:both.front.thetaDeg,base:both.front.baselineDeg,delta:both.front.thetaDeg-bare.front.thetaDeg,trip:both.front.trip,directShed,within5,signedStreamwiseShift:-Math.cos(both.front.thetaDeg*rad)+Math.cos(both.opposite.thetaDeg*rad)});
}
const downstream=cases.filter(x=>x.down===128), specimen=downstream.filter(x=>x.rpm===0&&x.re===180000&&x.h===.889);
console.log(JSON.stringify({n:cases.length,downstream128:{n:downstream.length,exactlyZeroDirect:downstream.filter(x=>x.directShed===0).length,within5:downstream.filter(x=>x.within5).length},specimen,cases},null,2));
