'use strict';
// Load the exact 108-pair geometry without running the earlier experiments.
const source=require('node:fs').readFileSync(__dirname+'/../stitch-lift/model.cjs','utf8');
const {P,G,standard,stitch,align,air,row,X,Y,Z,pi,rad,R,unit,cross,dot,length,scale,add,advance,assert}=
 new Function('require','__dirname',source.split('function lift(')[0]+
 'return {P,G,standard,stitch,align,air,row,X,Y,Z,pi,rad,R,unit,cross,dot,length,scale,add,advance,assert}')(require,__dirname);
const {sin,cos,exp}=Math;
const U0=150/3.6, period=60/1100;
let n=24;
const rotate=P.rotate;
const logistic=x=>1/(1+Math.exp(-x));
const j2=x=>x/2-sin(2*x)/4, j4=x=>3*x/8-sin(2*x)/4+sin(4*x)/32;
// Extra suction relative to a separated pressure plateau. Only transverse forces.
function strip(deg,cp){
 const x=deg*rad;
 return 2.25*j4(x)-(1-cp)*j2(x);
}
// Tangent to each of the two individual threads; alternative uses seam centerline.
function normals(width){
 return standard.map((m,k)=>{
  const arm=k%8<4?-1:1,u=(k%4+.5)/4,j=Math.floor(k/8);
  const at=z=>stitch(j,arm,z,width);
  const tangent=add(at(u+.001),scale(at(u-.001),-1));
  return unit(cross(m,tangent));
 });
}
const arms=normals(7),ridge=normals(0);
const weights=new Float64Array(standard.length),input=new Float64Array(standard.length);
standard.forEach((m,i)=>m.id=i);
const script=require('node:fs').readFileSync((process.argv[2]||__dirname+'/../../02-separation-model/model')+'/separation.js','utf8');
const hook='const amount=mix*smooth(80,1900,reK);';
assert(script.includes(hook));
const sandbox={};
new Function('window','incidence',script.replace(hook,'const amount=mix*incidence[n.id]*smooth(80,1900,reK);'))(sandbox,input);
const crossed=(normal,x,y,z)=>Math.min(1,Math.abs(normal[0]*x+normal[1]*y+normal[2]*z)/(Math.sqrt(x*x+y*y+z*z)||1));
assert(crossed(X,1,0,0)===1&&crossed(X,0,1,0)===0);
function initial(){return Array.from({length:n},()=>[0,0,-1]);}
function flow(v,q,w,h,old,dt,mode){
 const speed=length(v),a=air(w,h,n),e=unit(v),up=unit(cross(w,e)),side=cross(e,up);
 const F=P.forces(v,q,{...a,seamOn:false});
 const angleOn=!['base','line'].includes(mode),linked=!['base','angle'].includes(mode);
 const invQ=[-q[0],-q[1],-q[2],q[3]],E=rotate(invQ,e),W=rotate(invQ,w);
 const normalsHere=mode==='ridge'?ridge:arms;
 for(let j=0;j<standard.length;j++){
  const m=standard[j],c=dot(E,m),d=cross(W,m);
  const vel=i=>1.5*speed*(c*m[i]-E[i])-R*d[i];
  weights[j]=angleOn?crossed(normalsHere[j],vel(0),vel(1),vel(2)):1;
  input[j]=mode==="lockOnly"?1:weights[j];
  if(mode==="transitionOnly")weights[j]=1;
 }
 const rows=sandbox.SSWSeparation.evaluate({v,w,q,h,R,samples:standard,sectors:n,details:true}).rows;
 const lines=[],width=mode==='half'?3.5:mode==='double'?14:7;
 const next=[],logs=[];
 // Follow one actual quadrature marker in each flow sector while in the shoulder band.
 const track=mode!=='free'&&mode!=='legacy', hit=Array(n).fill(-1);
 const angles=new Float64Array(standard.length),sector=new Float64Array(standard.length);
 if(track){
  const inv=[-q[0],-q[1],-q[2],q[3]],ax=[e,up,side].map(t=>rotate(inv,t));
  for(let k=0;k<standard.length;k++){
   const m=standard[k],x=dot(ax[0],m);
   if(Math.abs(x)>.5)continue;
   const theta=Math.acos(x)/rad;
   const az=Math.atan2(dot(m,ax[2]),dot(m,ax[1]))/(2*pi);
   angles[k]=theta;sector[k]=az;
   const band=mode==='variable'?0.5/n:1/48;
   for(let j=Math.ceil(n*(az-band));j<=Math.floor(n*(az+band));j++){
    const i=(j+n)%n;
    if(Math.abs(theta-90)<3.5/(1000*R*rad)&&(hit[i]<0||Math.abs(theta-90)<Math.abs(angles[hit[i]]-90)))hit[i]=k;
   }
  }
 }
 let pressure=[0,0,0];
 const cp=mode==='cp0'?0:-.4;
 const lag=mode==='fast'?.5:mode==='slow'?2:1;
 for(let i=0;i<n;i++){
  const r=rows[i],az=2*pi*i/n,dir=add(scale(up,cos(az)),scale(side,sin(az)));
  const rel=1.5*speed-r.wallMps,re=2*R*rel/(1.5*1.5e-5);
  const tau=lag*R/rel, instant=mode==='static'||mode==='instantBL';
  const approach=(y,b,t)=>instant?b:b+(y-b)*exp(-dt/t);
  // Upstream transition, then laminar separation with possible reattachment.
  const trip=1-exp(-r.trip),pin=1-exp(-r.shed);
  const T=approach(old[i][0],trip,tau*(87-48)*rad);
  const A=mode==='noRA'?0:approach(old[i][1],
    logistic((re-2e5)/1e4)*(1-pin),tau*(100-87)*rad);
  const L=(1-T)*(1-A),B=(1-T)*A;
  const prev=old[i][2],k=prev>=0&&angles[prev]&&Math.abs(sector[prev]-i/n-Math.round(sector[prev]-i/n))<=(mode==='variable'?.5/n:1/48)&&mode!=='static'?prev:hit[i];
  next.push([T,A,k]);
  assert(Math.min(L,B,T)>-1e-10&&Math.abs(L+B+T-1)<1e-10);
  // Local near-seam separation can truncate the attached or reattached strip.
  const end=120-26*pin;
  const free=T*(strip(end,cp)-strip(87,cp))+B*(strip(Math.max(100,end),cp)-strip(100,cp));
  const lock=k<0?0:weights[k];
  let locked=k<0?0:angles[k];
  if(linked&&k>=0){
   // Same thread and corresponding points on contiguous stitch pairs.
   let angleSum=0,total=0;
   for(const offset of [-8,0,8]){
    const j=(k+offset+864)%864;
    if(!angles[j])continue;
    angleSum+=weights[j]*angles[j];total+=weights[j];
   }
   if(total>0)locked=angleSum/total;
  }
  const natural=L*87+(T+B)*end;
  const theta=natural+lock*(locked-natural);
  const load=free+lock*(strip(locked,cp)-strip(87,cp)-free);
  lines.push({dir,theta,load,k,lock});
 }
 for(let i=0;i<n;i++){
  const {dir,theta,load,k,lock}=lines[i];
  let th=theta;
  if(linked){
   // Periodic triangular kernel on the shoulder. Normalize physical span in mm.
   const step=2*pi*R*1000/n;
   let num=0,den=0;
   for(let j=1;j*step<width;j++){
    const b=1-j*step/width;den+=2*b;
    num+=b*(lines[(i+n-j)%n].theta+lines[(i+j)%n].theta);
   }
   th=(theta+num)/(1+den);
  }
  pressure=add(pressure,scale(dir,load+(strip(th,cp)-strip(theta,cp))));
  if(mode==='snapshot'){
   const xyz=scale(add(scale(e,cos(th*rad)),scale(dir,sin(th*rad))),R*1000);
   logs.push([i*360/n,k<0?0:1+Math.floor(k/8),lock,theta,th,...xyz]);
  }
 }
 const transverse=scale(pressure,.5*1.225*speed**2*R**2*2*pi/n);
 const force=add(add(F.gravity,F.drag),transverse);
 return {next,force,logs,y:transverse[1],base:F.magnus[1]};
}
function cycle(pole,count,mode,rpm=1100,U=U0){
 const w=scale(X,rpm*pi/30),v=scale(Z,U),q=align(pole,X);
 let state=initial(),out=[];
 for(let i=-count;i<count;i++){
  const r=advance(q,X,(i+.5)*2*pi/count);
  const f=flow(v,r,w,.722,state,60/rpm/count,mode);
  state=f.next;
  if(i>=0)out.push(f);
 }
 return out;
}
const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
function stats(a,rpm){
 const neg=mean(a.map(x=>+(x<0)));
 return [mean(a),Math.min(...a),Math.max(...a),neg*100,neg*60000/rpm,100*mean(a.map(x=>+(x<-.05)))];
}
const job=process.argv[3]||'test';
if(job==='split'||job==='matrix'||job==='grid'||job==='snapshot'){
 row(...(job==='snapshot'?['seams','phase','azimuth','pair','cross_sin','local_deg','line_deg','x_mm','y_mm','z_mm']:['sectors','seams','steps','mode','mean_N','min_N','max_N','negative_pct','negative_ms','below_minus_005_pct']));
 for(const [pole,num] of [[G.two,2],[G.four,4]]){
  if(job==='snapshot'){
   n=96;
   const d=cycle(pole,720,'snapshot');
   for(const i of [0,180,360,540])for(const r of d[i].logs)row(num,(i+.5)/2,...r);
  }else if(job==='split'){
   n=96;
   for(const mode of ['transitionOnly','lockOnly'])row(n,num,720,mode,...stats(cycle(pole,720,mode).map(f=>f.y),1100));
  }else if(job==='matrix'){
   n=96;
   for(const mode of ['base','angle','line','full','ridge','half','double'])
    row(n,num,720,mode,...stats(cycle(pole,720,mode).map(d=>d.y),1100));
  }else for(const [N,m] of [[24,720],[48,720],[96,360],[96,1440]]){
   n=N;row(n,num,m,'full',...stats(cycle(pole,m,'full').map(d=>d.y),1100));
  }
 }
}
if(job==='looper'||job==='holdout'){
 if(job==='holdout')n=96;
 row('pole','h_mm','step_ms','phase','dx_mm','dy_mm');
 const w=scale(Y,-1200*pi/30),a=-1.5*rad;
 function flight(q,h,dt){
  let v=[0,90*.44704*sin(a),-90*.44704*cos(a)],p=[0,1.8,0],s=initial();
  for(let t=0;t<1;t+=dt){
   const m=advance(q,w,dt/2),r=flow(v,m,w,h,s,dt,'full');
   const dv=scale(r.force,dt/P.MASS),dp=scale(add(v,scale(dv,.5)),dt);
   if(p[2]+dp[2]<=-16.764)return scale(add(p,scale(dp,(-16.764-p[2])/dp[2])),1000);
   p=add(p,dp);v=add(v,dv);q=advance(q,w,dt);s=r.next;
  }
  throw Error('plane');
 }
 for(const [name,pole] of [['blue',[-.6669342652788022,.735285620470135,-.12063889143585894]],['shaft',[.9444368058301054,-.03932567483176288,-.3263320564891758]]])
 for(const h of [.6604,.889])for(const dt of n===96?[.00025]:[.0005,.00025]){
  for(const phi of [0,90,180,270]){
   function one(bottom){
    let q=align(pole,Y);
    if(bottom)q=advance(q,Z,pi);
    return flight(advance(q,scale(Y,-1),phi*rad),h,dt);
   }
   const diff=add(one(true),scale(one(false),-1));
   row(name,h,dt*1000,phi,diff[0],diff[1]);
  }
 }
}
