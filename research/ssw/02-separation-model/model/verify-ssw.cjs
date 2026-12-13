'use strict';
const fs=require('node:fs'), vm=require('node:vm'), a=require('node:assert/strict');
const load=(dir,newModel)=>{
 global.window=global;
 for(const f of ['vendor/olb3-force.html.part',...(newModel?['separation.js']:[]),'vendor/physics.html.part'])vm.runInThisContext(fs.readFileSync(dir+'/'+f,'utf8').replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
 return {BallPhysics:global.BallPhysics,SSWSeparation:global.SSWSeparation,OLB3ForceSamples:global.OLB3ForceSamples};
};
const {BallPhysics:P,SSWSeparation:S,OLB3ForceSamples:samples}=load('.',true),old=load(process.argv[2]||'../grip-night/candidate-v5',false).BallPhysics;
const {dot,cross,length,add,rotate,scale}=P;
const sub=(x,y)=>add(x,scale(y,-1)), diff=(x,y)=>length(sub(x,y)), normal=x=>scale(x,1/length(x));
const oldSweep=JSON.parse(fs.readFileSync(process.argv[3]||'../ssw-pass/ssw-model-sweep.json'));
const file=fs.readFileSync('flight.js','utf8'), impl=file.slice(file.indexOf('function integrate('),file.indexOf('function atTime(')), run=new Function('P',impl+'\nreturn integrate')(P);
const speed=90*.44704, rpm=1200, w=[0,-rpm*2*Math.PI/60,0], q0=[0,0,0,1], U=[0,0,-speed], wind=[0,0,0];
const air={angularVelocity:w,drag:.35,seam:.08,seamOn:true,wind,ground:false,useOLB3:true,seamExperiment:true,seamHeightMm:.889};
const state={t:0,distance:0,p:[0,1.8,0],v:[0,-speed*Math.sin(Math.PI/120),-speed*Math.cos(Math.PI/120)],q:q0};
const integrate=(q,h,mode,N=24,dt=.0005,more={})=>run({opts:{launchTgt:55*.3048},state:{...state,q},w,air:{...air,sswMode:mode,sswSectors:N,seamHeightMm:h,...more}},false,dt);
const same=(x,y)=>a.equal(JSON.stringify(x),JSON.stringify(y));
const pressureIntegralErrors=[];
for(const angle of [70,83,91,113,133,143]){
 const t=angle*Math.PI/180, cp=x=>1-2.25*Math.sin(Math.min(x,t))**2;
 let x=0,y=0;const d=Math.PI/80000;
 for(let i=0;i<80000;i++){const theta=(i+.5)*d;x+=cp(theta)*Math.cos(theta)*Math.sin(theta)*d;y+=cp(theta)*Math.sin(theta)**2*d;}
 const err=diff(S.integral(t),[x,y]);pressureIntegralErrors.push(err);a.ok(err<1e-8);
}
const zero=integrate(q0,0,'separation'),off=integrate(q0,.889,'legacy',24,.0005,{seamOn:false});
same(zero.arr,off.arr);
const axis=normal([1,2,3]),half=.69,g=[...scale(axis,Math.sin(half)),Math.cos(half)];
const mul=(a,b)=>[...add(cross(a.slice(0,3),b.slice(0,3)),add(scale(a.slice(0,3),b[3]),scale(b.slice(0,3),a[3]))),a[3]*b[3]-dot(a.slice(0,3),b.slice(0,3))];
const rows=[];
for(const j of [0,4,23,69,113,176]){
 const q=oldSweep.samples.find(x=>x.i===j).q,v=[.7,1.3,-34],ww=[16,-83,22],wind=[2,-3,1];
 const opts={...air,angularVelocity:ww,wind,sswMode:'separation'};
 const force=P.forces(v,q,opts);
 same(old.forces(v,q,{...opts,sswMode:'legacy'}),P.forces(v,q,{...opts,sswMode:'legacy'}));
 same(old.forces(v,q,{...opts,seamOn:false}),P.forces(v,q,{...opts,seamOn:false}));
 const f2=P.forces(rotate(g,v),mul(g,q),{...opts,wind:rotate(g,wind),angularVelocity:rotate(g,ww)});
 const err=diff(f2.seam,rotate(g,force.seam));a.ok(err<1e-10,JSON.stringify({j,err,f2:f2.seam,target:rotate(g,force.seam),g,local:mul(g,q)}));
 rows.push({j,externalFrameErrorN:err});
}
const cycle=[];
for(const j of [0,36,69,113,176]){
 const q=oldSweep.samples.find(x=>x.i===j).q;let x=0,y=0,noSpin=0;
 for(let i=0;i<2048;i++){
  const p=P.advance(q,w,.05*(i+.5)/2048);
  const f=P.forces(U,p,{...air,sswMode:'separation'}),f0=P.forces(U,p,{...air,sswMode:'legacy'});
  x+=f.seam[0]/2048;y+=f0.seam[0]/2048;
  a.ok(dot(add(f.drag,f.seam),U)<0);
 }
 cycle.push({j,newMeanX_N:x,legacyMeanX_N:y});a.ok(Math.abs(x)>1e-4);a.ok(Math.abs(y)<1e-12);
}
const quick=process.env.SSW_QUICK==='1';
const sweep=[];
for(const g of oldSweep.samples.filter(x=>x.i%(quick?24:2)===0)){
 const f=integrate(g.q,g.h,'separation',quick?24:48);a.equal(f.event,'plane');
 sweep.push({...g,newX:(f.end.p[0]-off.end.p[0])*1000,newUp:(f.end.p[1]-off.end.p[1])*1000});
}
const grid=[];
for(const i of [0,36,70,112,176]){
 const q=oldSweep.samples.find(r=>r.i===i).q,h=.889;
 const r=[24,48,96].map(N=>[N,integrate(q,h,'separation',N)]);
 const fine=integrate(q,h,'separation',48,.00025);
 grid.push({i,stepsMm:1000*diff(r[1][1].end.p,fine.end.p),sectors24to48Mm:1000*diff(r[0][1].end.p,r[1][1].end.p),sectors48to96Mm:1000*diff(r[1][1].end.p,r[2][1].end.p)});
}
const spans=[];
for(const h of [.6604,.889]){
 const s=sweep.filter(r=>r.h===h);const span=k=>Math.max(...s.map(x=>x[k]))-Math.min(...s.map(x=>x[k]));
 spans.push({h,n:s.length,legacyX:span('x'),newX:span('newX'),legacyY:span('up'),newY:span('newUp')});
}
const result={sectors:quick?24:48,pressureIntegralErrors,rows,zeroHeightExact:true,legacyExact:true,cycle,spans,grid,sweep};
fs.writeFileSync(quick?'ssw-engine-quick.json':'ssw-engine-test.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({...result,sweep:undefined},null,2));
