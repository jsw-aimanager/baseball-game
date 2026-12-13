'use strict';
const fs=require('node:fs'),profile=require('../surface-pressure/profile.json');
const job=process.argv[3]||'lab';
let s=fs.readFileSync(__dirname+'/../seam-incidence/model.cjs','utf8').split('const job=')[0];
const old='pressure=add(pressure,scale(dir,load+(strip(th,cp)-strip(theta,cp))));';
if(!s.includes(old))throw Error('upstream changed');
s=s.replace(old,'logs.push([th,dir[1],load+strip(th,cp)-strip(theta,cp)]);pressure=add(pressure,scale(dir,lookup(th,2)+R*length(cross(w,e))/(.2*speed)*lookup(th,3)*cos(i*2*pi/n)));')
 .replace('w,.722,state','w,U===45?.762:.722,state');
// Scale the spherical geometry only for the 75 mm reference.
if(job==='reference')s=s.replace("source.split('function lift(')[0]",'source.split("function lift(")[0].replace("fs.readFileSync(root+\'/\'+f,\'utf8\')","fs.readFileSync(root+\'/\'+f,\'utf8\').replace(\'R=0.0366\',\'R=0.0375\')")');
const {cycle,G,assert,row,initial,flow,advance,Y,Z,pi,scale,rad,cos,sin,P,align,add,R,mean,stats,n}=
 new Function('require','__dirname','lookup',s+'n=96;return {cycle,G,assert,row,initial,flow,advance,Y,Z,pi,scale,rad,cos,sin,P,align,add,R,mean,stats,n}')(require,__dirname,lookup);
assert.equal(R,job==='reference'?.0375:.0366);
function cp(t,b,recover){
 const flat=recover>=4;
 if(flat)recover-=2;
 const u=t<b?100*(t/b-1):recover&&!flat?t-b:0;
 const a=recover<2?profile.cp:profile.fit[3-recover];
 if(u<=-90)return (recover===3?0:1)+(a[0]-(recover===3?0:1))*(100+u)/10;
 if(u>=40)return a.at(-1);
 const k=(u+90)/5,i=Math.floor(k);
 return a[i]+(a[i+1]-a[i])*(k-i);
}
function integral(b,r,m){
 let v=0;
 for(let i=0;i<m;i++){
  const t=(i+.5)*180/m;
  v-=cp(t,b,r)*sin(t*rad)**(r>=3&&r%2?3:2)*pi/m;
 }
 return v;
}
const table=Array.from({length:321},(_,i)=>[0,1,2,3,4,5].map(r=>integral(55+i/4,r,720)));
function lookup(b,r){
 const k=(b-55)*4,i=Math.floor(k);
 assert(i>=0&&i<320);
 return table[i][r]+(k-i)*(table[i+1][r]-table[i][r]);
}
for(let b=60;b<=120;b+=.37)for(let r of [0,1,2,3,4,5]){
 assert(Math.abs(lookup(b,r)-integral(b,r,2880))<.0001);
 if(r>=2)continue;
 assert(Math.abs(cp(0,b,r)-1)<1e-9);
 assert.equal(cp(180,b,r),r?profile.cp.at(-1):profile.cp[18]);
}

if(job==='sweep'||['fine','aoki','re144','re140'].includes(job)){
 const ref=[[.05,1,.05,8.3,.15],[.10,.7,.07,11,.16],[.15,7.9,.17,9,.17],[.20,9.3,.18,11.6,.21]];
 const aoki=job==='aoki',U=aoki?150/3.6:job.startsWith("re")?Number(job.slice(2))*1000*1.5e-5/(2*R):34.9,m=job==='fine'?1440:720;
 if(aoki)ref.splice(0,4,[R*1100*pi/30/U,null,null,null,null]);
 row('S','rpm','seams','steps','sep_ref_deg','sep_deg','CL_ref','A','B','fixed','linear','min_linear_N','negative_ms','min_A_N','min_B_N','max_B_N','max_common_error_lower_bound','max_linear_N');
 for(const [S,...targets] of ref){
  const rpm=S*U/R*30/pi,Q=.5*1.225*U**2*pi*R**2,rows=[];
  for(const j of [2,4]){
   const frames=cycle(j===2?G.two:G.four,m,'full',rpm,U);
   const sep=mean(frames.map(f=>f.logs[0][0]-f.logs[n/2][0]));
   const A=frames.map(f=>2*mean(f.logs.map(([b,d])=>lookup(b,2)*d)));
   const B=frames.map(f=>2*mean(f.logs.map(([b,d])=>lookup(b,3)*d*d)));
   const y=A.map((a,i)=>Q*(a+S/.20*B[i]));
   assert(y.every((t,i)=>Math.abs(t-frames[i].y)<1e-9));
   assert(Math.min(...B)>0);
   const a=mean(A),b=mean(B),refCL=targets[j-1];
   rows.push({a,b,refCL,out:[S,rpm,j,m,targets[j-2],sep,refCL,a,b,a+b,a+b*S/.20,Math.min(...y),stats(y,rpm)[4],Q*Math.min(...A),Q*Math.min(...B),Q*Math.max(...B)],peak:Math.max(...y)});
  }
  const [p,q]=rows;
  // Minimax lower bound for any gain common to both seam orientations.
  const E=aoki?null:Math.abs(q.b*(p.refCL-p.a)-p.b*(q.refCL-q.a))/(p.b+q.b);
  for(const r of rows)row(...r.out,E,r.peak);
 }
}
if(job==='looper'||job==='holdout'){
 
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
