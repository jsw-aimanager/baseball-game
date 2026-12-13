'use strict';
const fs=require('node:fs'),profile=require('./profile.json');
const job=process.argv[3]||'lab';
let s=fs.readFileSync(__dirname+'/../seam-incidence/model.cjs','utf8').split('const job=')[0];
const old='pressure=add(pressure,scale(dir,load+(strip(th,cp)-strip(theta,cp))));';
if(!s.includes(old))throw Error('upstream changed');
s=s.replace(old,'logs.push([th,dir[1],load+strip(th,cp)-strip(theta,cp)]);pressure=add(pressure,scale(dir,lookup(th,2)+lookup(th,3)*cos(i*2*pi/n)));')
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
if(['lab','reference','field'].includes(job)){
 const ref=job==='reference',U=ref?45:150/3.6,rpm=ref?240*30/pi:1100,Q=.5*1.225*U**2*pi*R**2;
 const grid=Array.from({length:19},(_,i)=>10*i);
 if(job==='field')row('seams','phase_deg','az_deg','sep_deg',...grid.map(t=>'Cp_'+t));
 else row('seams','steps','model','mean_N','min_N','max_N','negative_pct','negative_ms','below_minus_005_pct','mean_CL','min_CL','max_CL','A1_N');
 for(const count of job==='field'?[720]:[360,720])for(const j of ref?[4]:[2,4]){
  const frames=cycle(j===4?G.four:G.two,count,'full',rpm,U);
  if(job==='field'){
   for(let i=0;i<count;i+=180)frames[i].logs.forEach(([b],k)=>{
    if(k%4===0)row(j,(i+.5)*360/count,k*360/n,b,...grid.map(t=>cp(t,b,2)+cp(t,b,3)*cos(k*2*pi/n)*sin(t*rad)));
   });
   continue;
  }
  for(const [r,name] of [[-1,'original'],[0,'flat'],[1,'recovery'],[4,'directional_flat'],[2,'directional']]){
   const a=frames.map(f=>{
    const y=2*Q*mean(f.logs.map(([b,d,l])=>d*(r<0?l:lookup(b,r)+(r>=2?lookup(b,r+1)*d:0))));
    if(r===2)assert(Math.abs(f.y-y)<1e-9);
    return y;
   });
   const h=[cos,sin].map(fn=>2*mean(a.map((v,i)=>v*fn((i+.5)*2*pi/count))));
   const z=stats(a,rpm);
   row(j,count,name,...z,...z.slice(0,3).map(v=>v/Q),Math.hypot(...h));
  }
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
