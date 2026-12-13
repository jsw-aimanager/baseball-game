'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const dir=process.argv[2] || __dirname+'/../../02-separation-model/model';
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
global.window=global;
for(const name of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
  vm.runInThisContext(read(name).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics;
const U=70*.44704, v=[0,0,-U], area=Math.PI*P.R**2;
const two=[-0.006841779144676097,-0.18396947410152825,0.9108735909806516,0.36934770056270194];
const runs=[];
for(const sectors of [24,48]) for(const rpm of [0,50,-50]){
  const params={angularVelocity:[rpm*Math.PI/30,0,0],wind:[0,0,0],sswMode:'separation',
    seamOn:true,seamExperiment:true,seamHeightMm:.722,useOLB3:true,sswSectors:sectors,drag:.35};
  const x=[];
  for(let i=0;i<720;i++){
    const q=P.advance(two,[1,0,0],Math.PI*i/360);
    const f=P.forces(v,q,params);
    assert.equal(Math.abs(f.magnus[0]),0);
    x.push(f.seam[0]/(.5*1.225*U*U*area));
  }
  runs.push({rpm,sectors,x});
}
console.log(JSON.stringify(runs));
