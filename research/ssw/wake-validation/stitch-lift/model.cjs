'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const root=process.argv[2]||__dirname+'/../../02-separation-model/model';
global.window=global;
for(const f of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
 vm.runInThisContext(fs.readFileSync(root+'/'+f,'utf8').replace('for(const n of samples){','for(const n of samples){if(n===null)continue;').replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=BallPhysics,{dot,cross,unit,scale,add,length,advance,rotate,R}=P;
const G={"re":[[0.0124529229,-0.0136728416,-0.000717052],[-0.3164785648,-0.0914656837,-0.1492376167],[0.1362971634,-0.1399031045,-0.2009924935],[-0.0178926997,0.113856276,-0.0961070964],[0.0016175143,0.0006060255,0.0038367735],[0.0038789036,0.006870144,-0.0057298832],[-0.0044630663,0.0046826988,0.0074779769],[0.0022823799,0.0000863207,-0.0027107229],[-0.0015395483,0.0024248798,-0.0011117967],[-0.0012248202,0.0002756956,-0.0032911077],[-0.0000286874,0.0019057414,-0.0008193434],[-0.0001713499,0.000936133,-0.0019955488],[-0.0004426481,0.0013848064,0.0006530879]],"im":[[0,0,0],[0.0015652972,0.2982195767,-0.1984400198],[-0.1643900241,0.1690460882,0.2452920943],[-0.1319209467,-0.0636258847,-0.0417804255],[0.0007063273,0.0019309929,-0.0110073404],[0.0099510535,0.0061838942,0.0066003084],[-0.003972801,0.0039221102,-0.0006325193],[-0.001275841,0.004918005,-0.0000237811],[-0.0008822106,-0.0005017916,-0.0032729811],[0.0005935688,0.0033453906,0.000082652],[-0.0017741751,0.0002136323,0.00105774],[-0.0001274986,-0.000165205,0.0018260739],[-0.0002553317,-0.0012693966,0.0004495151]],"four":[0.48369169676418505,-0.4866219990827577,-0.7274897748354159],"two":[0.365990988057098,-0.6425758623245386,0.6731618362762887],"rms_mm":0.2725883483061779};
const pi=Math.PI,rad=pi/180,X=[1,0,0],Y=[0,1,0],Z=[0,0,-1],I=[0,0,0,1];
function center(t){
 const p=G.re[0].slice();
 for(let k=1;k<G.re.length;k++)for(let j=0;j<3;j++)
  p[j]+=2*(G.re[k][j]*Math.cos(k*t)-G.im[k][j]*Math.sin(k*t));
 return unit(p);
}
const steps=8640, curve=Array.from({length:steps+1},(_,i)=>center(i*2*pi/steps)),s=[0];
for(let i=1;i<=steps;i++)s.push(s[i-1]+1000*R*length(add(curve[i],scale(curve[i-1],-1))));
const L=s.at(-1);
function arc(f){
 const d=((f%1+1)%1)*L;
 let lo=0,hi=steps;
 while(hi-lo>1){const m=(lo+hi)>>1;if(s[m]<d)lo=m;else hi=m}
 return center(2*pi/steps*(lo+(d-s[lo])/(s[hi]-s[lo])));
}
function stitch(i,side,u,width){
 const f=(i+.5*u)/108,n=arc(f),t=unit(add(arc(f+.00001),scale(arc(f-.00001),-1)));
 const b=unit(cross(n,t)),a=side*u*width/(2000*R);
 return add(scale(n,Math.cos(a)),scale(b,Math.sin(a)));
}
function mesh(width=7,N=4){
 const ns=[];
 for(let i=0;i<108;i++)for(const side of [-1,1])for(let j=0;j<N;j++)
  ns.push(stitch(i,side,(j+.5)/N,width));
 assert(ns.every(n=>Math.abs(length(n)-1)<1e-10));
 return ns;
}
const standard=mesh(),original=global.OLB3ForceSamples;
// Preserve the reference quadrature denominator when removing a pair.
const raw=SSWSeparation.evaluate;
let active=standard;
global.SSWSeparation={evaluate:o=>raw({...o,samples:active})};
function align(a,b){
 const v=cross(a,b);
 return advance(I,unit(v),Math.atan2(length(v),dot(a,b)));
}
function air(w,h,sectors=24){
 return {angularVelocity:w,drag:.35,seamOn:true,seamExperiment:true,useOLB3:true,
  sswMode:'separation',sswSectors:sectors,seamHeightMm:h,wind:[0,0,0],ground:false};
}
const fmt=x=>typeof x==='number'?+x.toFixed(9):x;
const row=(...a)=>console.log(a.map(fmt).join(','));
function lift(pole,U,rpm,ns,n=180,sectors=24,h=.722){
 active=ns;
 const q=align(pole,X),p=air(scale(X,rpm*pi/30),h,sectors),v=scale(Z,U);
 let sum=0,lo=Infinity,hi=-Infinity,m=0;
 for(let j=0;j<n;j++){
  const r=advance(q,X,(j+.5)*2*pi/n),f=P.forces(v,r,p);
  m=f.magnus[1];
  const y=m+f.seam[1];sum+=y;lo=Math.min(lo,y);hi=Math.max(hi,y);
 }
 return [sum/n,m,sum/n-m,lo,hi,sum/n/(.5*1.225*pi*R**2*U**2)];
}
const job=process.argv[3]||'lift';
if(job==='xyz'){
 row('id','arm','u','x_mm','y_mm','z_mm');
 for(let i=0;i<108;i++)for(const side of [-1,1])for(let j=0;j<=8;j++)
  row(i+1,side,j/8,...scale(stitch(i,side,j/8,7),1000*R+.722));
}else if(job==='lift'){
 assert(Math.abs(L-393.15208)<.001);
 for(const [axis,n] of [[G.two,2],[G.four,4]]){
  assert.equal(curve.slice(1).filter((c,i)=>dot(c,axis)*dot(curve[i],axis)<0).length,n);
  assert(length(add(rotate(align(axis,X),axis),scale(X,-1)))<1e-8);
 }
 row('mesh','speed_mps','rpm','seams','mean_N','baseline_N','correction_N','min_N','max_N','CL');
 for(const [U,rpm] of [[150/3.6,1100],[35.8,1500]])for(const [axis,n] of [[G.two,2],[G.four,4]]){
  for(const [name,ns,count,sectors] of [['original',original],['line',mesh(0)],['w5',mesh(5)],['w7',standard],['w8',mesh(8)],['dense',mesh(7,8),360,48],['rev',standard],['zero',standard]]){
   const rate=name==='rev'?-rpm:rpm;
   const a=lift(axis,U,rate,ns,count,sectors,name==='zero'?0:.722);
   row(name,U,rate,n,...a);
   if(name==='zero')assert(Math.abs(a[2])<1e-10);
  }
 }
}else if(job==='remove'){
 row('seams','id','phases','full_minus_removed_N');
 for(const [axis,n] of [[G.two,2],[G.four,4]])for(const count of [96,192]){
  const test=ns=>lift(axis,150/3.6,1100,ns,count)[0],base=test(standard);
  for(let i=0;i<108;i++){
   const ns=standard.slice();
   ns.fill(null,i*8,i*8+8);
   row(n,i+1,count,base-test(ns));
  }
 }
}
else if(job==='looper'){
 row('mesh','height_mm','pole','dt_ms','phase_deg','dx_mm','dy_mm');
 const w=scale(Y,-1200*pi/30),a=-1.5*rad;
 function flight(q,p,dt){
  let state={t:0,p:[0,1.8,0],v:[0,90*.44704*Math.sin(a),-90*.44704*Math.cos(a)],q,distance:0};
  while(state.t<1){
   const next=P.step(state,dt,p);
   if(next.p[2]<=-16.764){
    let l=0,r=dt;
    for(let i=0;i<22;i++){
     const t=(l+r)/2;
     if(P.step(state,t,p).p[2]<=-16.764)r=t;else l=t;
    }
    return scale(P.step(state,r,p).p,1000);
   }
   state=next;
  }
  throw Error('plane');
 }
 for(const [name,pole] of [['blue',[-.6669342652788022,.735285620470135,-.12063889143585894]],['shaft',[.9444368058301054,-.03932567483176288,-.3263320564891758]]])
 for(const h of [.6604,.889])for(const [tag,ns,dt] of [['original',original,.002],['w7',standard,.002],['w7',standard,.001]]){
  active=ns;
  for(const phi of [0,90,180,270]){
   function one(bottom){
    let q=align(pole,Y);
    if(bottom)q=advance(q,Z,pi);
    return flight(advance(q,scale(Y,-1),phi*rad),air(w,h),dt);
   }
   const diff=add(one(true),scale(one(false),-1));
   row(tag,h,name,dt*1000,phi,diff[0],diff[1]);
  }
 }
}
