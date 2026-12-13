'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const dir=process.argv[2] || __dirname+'/../../02-separation-model/model';
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
global.window=global;
for(const name of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
  vm.runInThisContext(read(name).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics;
const {add,scale,dot,cross,unit,length:norm}=P;
const rad=Math.PI/180, speed=150/3.6, dist=16.5, rpm=2400;
const sub=(a,b)=>add(a,scale(b,-1));
const angle=(a,b)=>Math.atan2(norm(cross(a,b)),dot(a,b))/rad;
const num=x=>Number(x.toFixed(7));
function pitch({yaw=0,wind=0,mode='live',dt=.001,tilt=30,gravity=9.80665,seamOn=false}={}){
 const right=[Math.cos(yaw),0,Math.sin(yaw)],up=[0,1,0];
 const forward=cross(up,right),v0=scale(forward,speed);
 const axis=add(scale(right,Math.cos(tilt*rad)),scale(up,-Math.sin(tilt*rad)));
 const omega=scale(axis,rpm*Math.PI/30);
 const air={angularVelocity:omega,wind:[wind,0,0],gravity,drag:.35,seamOn,ground:false,
  useOLB3:true,seamExperiment:true,seamHeightMm:.722,sswMode:'separation',sswSectors:48};
 const q0=[0,0,0,1],m0=P.forces(v0,q0,air).magnus;
 function forces(v,q){
  const U=sub(v,air.wind);
  let w=omega;
  // Hypothetical axis kept transverse to flight and at constant bank.
  if(mode==='follow'){
   const r=unit(cross(U,up)),u=unit(cross(r,U));
   w=scale(add(scale(r,Math.cos(tilt*rad)),scale(u,-Math.sin(tilt*rad))),norm(omega));
  }
  const f=P.forces(v,q,{...air,angularVelocity:w});
  let m=f.magnus;
  if(mode==='fixedForce')m=m0;
  if(mode==='fixedDirection')m=scale(unit(m0),norm(m));
  return {m,w,U,a:scale(add(sub(f.total,f.magnus),m),1/P.MASS)};
 }
 function step(s,h){
  if(mode==='live')return P.step(s,h,air);
  assert(!seamOn);
  const k=(v)=>({v,a:forces(v,q0).a});
  const k1=k(s.v),k2=k(add(s.v,scale(k1.a,h/2))),k3=k(add(s.v,scale(k2.a,h/2))),k4=k(add(s.v,scale(k3.a,h)));
  const advance=(x,key)=>x.map((t,i)=>t+h/6*(k1[key][i]+2*k2[key][i]+2*k3[key][i]+k4[key][i]));
  return {t:s.t+h,p:advance(s.p,'v'),v:advance(s.v,'a'),q:q0};
 }
 let s={p:[0,1.8,0],v:v0,t:0,q:q0,distance:0};
 const samples=[];
 for(const target of [0,dist/2,dist]){
  while(-s.p[2]+1e-10<target){
   const next=step(s,dt);
   if(-next.p[2]<target){s=next;continue}
   let l=0,h=dt;
   for(let i=0;i<32;i++){const mid=(h+l)/2;if(-step(s,mid).p[2]<target)l=mid;else h=mid}
   s=step(s,h);break;
  }
  const {m,w,U}=forces(s.v,s.q);
  if(mode==='live')assert(Math.abs(dot(m,U))<1e-10);
  samples.push({distance_m:target,t_s:s.t,x_m:s.p[0],y_m:s.p[1],speed_kmh:norm(s.v)*3.6,
    direction_change_deg:angle(v0,s.v),world_axis_change_deg:angle(w,omega),
    axis_to_air_deg:angle(w,U),gyro_rpm:dot(w,unit(U))*30/Math.PI,
    magnus_x_N:m[0],magnus_y_N:m[1],magnus_z_N:m[2],magnus_turn_deg:angle(m,m0)});
 }
 return samples;
}
const cases={live:{},fixedDirection:{mode:'fixedDirection'},fixedForce:{mode:'fixedForce'},follow:{mode:'follow'},
 noGravity:{gravity:0},mirror:{tilt:-30},withSeams:{seamOn:true}};
const report={};
for(const [name,opts] of Object.entries(cases)){
 const dt=opts.seamOn ? .00025 : .001;
 const series=pitch({...opts,dt}),fine=pitch({...opts,dt:dt/2});
 const diff=norm(['x_m','y_m'].map(k=>series[2][k]-fine[2][k]));
 assert(diff<.0001);
 report[name]={samples:series,stepDifference_mm:diff*1000};
}
const end=name=>report[name].samples[2];
assert(Math.abs(end('live').x_m+end('mirror').x_m)<1e-9);
assert(Math.abs(end('noGravity').gyro_rpm)<1e-8);
// Pitch-to-pitch controller. All yaw commands apply before release only.
const reach=(yaw,wind)=>pitch({yaw,wind,dt:.002})[2].x_m;
const gain=(reach(.0001,0)-reach(-.0001,0))/.0002;
const controls={};
for(const [test,noise] of [['clean',0],['alternating_sensor',.02]]){
 controls[test]={};
 for(const [name,kp,ki,kd] of [['open',0,0,0],['P',.4,0,0],['PI',.4,.45,0],['PID',.4,.45,.08]]){
  let yaw=0,sum=0,prev=0;
  const rows=[];
  for(let i=0;i<24;i++){
   const wind=i<12?0:3;
   const x=reach(yaw,wind),error=-(x+noise*(-1)**i);
   rows.push({throw:i+1,wind_mps:wind,yaw_deg:yaw/rad,x_cm:x*100});
   sum+=error;
   yaw=(kp*error+ki*sum+kd*(error-prev))/gain;
   prev=error;
  }
  const rms=rs=>Math.sqrt(rs.reduce((s,r)=>s+r.x_cm**2,0)/rs.length);
  controls[test][name]={lateCalmRMS_cm:rms(rows.slice(8,12)),lateWindRMS_cm:rms(rows.slice(20)),rows};
 }
}
function line(...values){
 console.log(values.map(v=>typeof v==='number'?num(v):v).join(','));
}
if(process.argv[3]==='control'){
 line('test','controller','throw','wind_mps','yaw_deg','x_cm','lateCalmRMS_cm','lateWindRMS_cm');
 for(const [test,group] of Object.entries(controls))for(const [name,c] of Object.entries(group)){
  for(const r of c.rows)line(test,name,r.throw,r.wind_mps,r.yaw_deg,r.x_cm,c.lateCalmRMS_cm,c.lateWindRMS_cm);
 }
}else{
 line('case',...Object.keys(report.live.samples[0]),'stepDifference_mm');
 for(const [name,c] of Object.entries(report))for(const r of c.samples)
  line(name,...Object.values(r),c.stepDifference_mm);
}
