'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const dir=process.argv[2] || __dirname+'/../../02-separation-model/model';
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
global.window=global;
for(const name of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
  vm.runInThisContext(read(name).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics;
const {dot,cross,scale,add,unit,rotate,R,MASS:m}=P;
const {PI,sin,cos}=Math, norm=a=>Math.hypot(...a), rho=1.225;
const sub=(a,b)=>add(a,scale(b,-1)), I=.4*m*R*R, area=PI*R*R;
const angle=(a,b)=>Math.atan2(norm(cross(a,b)),dot(a,b))*180/PI;
const axis=[cos(PI/6),-sin(PI/6),0], w0=scale(axis,2400*PI/30);
const points=global.OLB3ForceSamples;
const normalized=q=>scale(q,1/norm(q));
const inverse=([x,y,z,w])=>[-x,-y,-z,w];
const air={drag:.35,seamOn:true,seamExperiment:true,useOLB3:true,wind:[0,0,0],
  sswMode:'separation',sswSectors:48,seamHeightMm:.722};
function torque(q,v,w,mode,f){
 if(mode==='fixed')return [0,0,0];
 const speed=norm(v), S=R*norm(w)/speed;
 assert(S>.11 && S<.29);
 const cm=.0223*S*S-.0205*S+.0015;
 const T=.5*rho*speed**2*area*2*R*cm, k=unit(w);
 assert(Math.abs(T/I-(5*PI*rho*2*R/(4*m))*cm*speed**2)<1e-10);
 if(!f)return scale(k,T);
 // Projected windward area weights for rotational shear only.
 // n x (k x n) = k - n (n.k). Compute in the ball frame.
 const inv=inverse(q), e=rotate(inv,unit(v)), a=rotate(inv,k);
 let x=0,y=0,z=0,sum=0;
 for(const n of points){
  const weight=mode==='uniform'?1:Math.max(0,dot(e,n));
  const d=weight*dot(a,n);
  x+=d*n[0]; y+=d*n[1]; z+=d*n[2]; sum+=weight;
 }
 assert(sum>0);
 const distribution=rotate(q,scale(sub(a,scale([x,y,z],1/sum)),mode==='uniform'?1.5:4/3));
 const residual=scale(sub(distribution,k),f*T);
 const along=scale(k,dot(k,residual));
 const tau=add(scale(k,T),mode==='parallel'?along:mode==='perp'?sub(residual,along):residual);
 assert(dot(tau,w)<=1e-14);
 return tau;
}
// World coordinates: position, linear velocity, angular momentum, quaternion xyzw.
function rhs(s,opts){
 const v=s.slice(3,6), w=scale(s.slice(6,9),1/I), q=normalized(s.slice(9));
 const f=P.forces(v,q,{...air,angularVelocity:w});
 const tau=torque(q,v,w,opts.mode,opts.f);
 const r=q.slice(0,3), dq=scale([...add(scale(w,q[3]),cross(w,r)),-dot(w,r)],.5);
 return [...v,...scale(f.total,1/m),...tau,...dq];
}
function step(s,h,opts){
 const k1=rhs(s,opts),k2=rhs(add(s,scale(k1,h/2)),opts);
 const k3=rhs(add(s,scale(k2,h/2)),opts),k4=rhs(add(s,scale(k3,h)),opts);
 const next=s.map((x,i)=>x+h*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6);
 assert(norm(next.slice(6,9))<=norm(s.slice(6,9))+1e-13);
 return [...next.slice(0,9),...normalized(next.slice(9))];
}
function flight(mode,f,h,phase=0){
 const q0=P.advance([0,0,0,1],axis,phase*PI/180);
 let s=[0,1.8,0,0,0,-150/3.6,...scale(w0,I),...q0];
 const opts={mode,f}, rows=[];
 let peak=0;
 function record(t,final){
  const w=scale(s.slice(6,9),1/I),v=s.slice(3,6),q=s.slice(9);
  const tau=torque(q,v,w,mode,f),k=unit(w);
  const parallel=dot(tau,k), perp=sub(tau,scale(k,parallel));
  const force=P.forces(v,q,{...air,angularVelocity:w});
  rows.push([mode,f,h*1000,phase,final?'plate':'sample',t,-s[2],s[0]*1000,s[1]*1000,
   norm(w)*30/PI,angle(axis,w),peak,angle(v,w),...k,parallel*1000,norm(perp)*1000,
   ...scale(tau,1000),force.magnus[0],force.seam[0]]);
 }
 record(0,false);
 for(let i=1;i<=Math.ceil(1/h);i++){
  const next=step(s,h,opts);
  if(next[2]<=-16.5){
   let l=0,r=h;
   for(let j=0;j<24;j++){
    const mid=(l+r)/2;
    if(step(s,mid,opts)[2]>-16.5)l=mid;else r=mid;
   }
   s=step(s,r,opts); peak=Math.max(peak,angle(axis,s.slice(6,9)));
   assert(Math.abs(s[2]+16.5)<1e-7);
   record((i-1)*h+r,true);
   if(mode==='fixed'||f===0)assert(peak<1e-9);
   if(mode==='fixed')assert(Math.abs(norm(s.slice(6,9))/I-norm(w0))<1e-10);
   return rows;
  }
  s=next;
  peak=Math.max(peak,angle(axis,s.slice(6,9)));
  if(i%Math.round((process.argv[3]==='dense' ? .001 : .05)/h)===0)record(i*h,false);
 }
 throw Error('plate not reached');
}
console.log('mode,f,step_ms,phase_deg,event,time_s,distance_m,x_mm,y_mm,rpm,axis_deg,peak_axis_deg,axis_to_v_deg,axis_x,axis_y,axis_z,tau_parallel_mNm,tau_perp_mNm,tau_x_mNm,tau_y_mNm,tau_z_mNm,magnus_x_N,seam_x_N');
function run(mode,f,h,phase=0){
 const rows=flight(mode,f,h,phase);
 for(const row of rows)console.log(row.map(x=>typeof x==='number'?+x.toFixed(9):x).join(','));
 return rows.at(-1);
}
if(process.argv[3]==='dense'){
 run('full',.5,.00025);
 process.exitCode=0;
}else{
for(const [mode,f] of [['fixed',0],['decay',0],['full',.5],['full',1],['parallel',.5],['perp',.5],['full',.25]]){
 const a=run(mode,f,.0005);
 if(['fixed','decay','full'].includes(mode)&&f!==.25){
  const b=run(mode,f,.00025);
  assert(Math.hypot(a[7]-b[7],a[8]-b[8])<.05);
  assert(Math.abs(a[9]-b[9])<.01 && Math.abs(a[10]-b[10])<.001);
 }
}
for(const phase of [90,180,270]){
 run('decay',0,.0005,phase);
 run('full',.5,.0005,phase);
}
run('uniform',.5,.0005);
for(const mode of ['decay','full']){
 const f=mode==='full' ? .5 : 0;
 const a=run(mode,f,.000125);
 assert(a[9]<2400 && a[9]>0);
}
}
