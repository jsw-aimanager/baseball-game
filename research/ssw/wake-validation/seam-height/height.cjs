'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const dir=process.argv[2] || __dirname+'/../../02-separation-model/model';
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
global.window=global;
for(const name of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
  vm.runInThisContext(read(name).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics, source=read('flight.js');
const integrate=new Function('P',source.slice(source.indexOf('function integrate('),
    source.indexOf('function atTime('))+'\nreturn integrate')(P);
const w=[40*Math.PI,0,0], rpm=1200;
const heights=[0,0.635,0.9906];
const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
console.log('speed_mps,yaw_deg,sectors,step_ms,phases,height_mm,mean_Fx_N,min_Fx_N,max_Fx_N,x_vs_zero_mm,zero_return');
for(const speed of [40,30]) for(const yaw of [-30,0,30]){
  const angle=yaw*Math.PI/360;
  const state={p:[0,1.8,0],v:[0,0,-speed],q:[0,Math.sin(angle),0,Math.cos(angle)],distance:0,t:0};
  for(const [n,dt,count] of [[24,.001,180],[48,.001,360],[48,.0005,720]]){
    const opts={launchTgt:16};
    const air={angularVelocity:w,wind:[0,0,0],ground:false,drag:.35,seam:.08,
      seamOn:true,useOLB3:true,seamExperiment:true,sswMode:'separation',sswSectors:n};
    function trial(h,off=false){
      const params={...air,seamHeightMm:h,seamOn:!off};
      const fx=Array.from({length:count},(_,j)=>{
        const q=P.advance(state.q,w,60/rpm*(j+.5)/count);
        return P.forces(state.v,q,params).seam[0];
      });
      const path=integrate({state,air:params,w,opts},off,dt);
      assert.equal(path.event,'plane');
      return {fx,path:path.arr,x:path.end.p[0]};
    }
    const ref=trial(0), low=trial(heights[1]), high=trial(heights[2]);
    assert.deepEqual(trial(0),ref);
    assert.deepEqual(trial(heights[2],true),ref);
    assert.ok(ref.fx.every(x=>x===0));
    for(const [i,res] of [ref,low,high].entries()){
      const f=res.fx;
      console.log([speed,yaw,n,dt*1000,count,heights[i],
        ...[avg(f),Math.min(...f),Math.max(...f),1000*(res.x-ref.x)].map(x=>x.toFixed(8)),'pass'].join(','));
    }
  }
}
