'use strict';
const fs=require('node:fs'),profile=require('../surface-pressure/profile.json');
const job=process.argv[3]||'lab';
let s=fs.readFileSync(__dirname+'/../seam-incidence/model.cjs','utf8').split('const job=')[0];
const old='pressure=add(pressure,scale(dir,load+(strip(th,cp)-strip(theta,cp))));';
if(!s.includes(old))throw Error('upstream changed');

// Measure proximity to the unmodified separation line, independently of the outcome.
const inject=`
 const radius=(job==='wide'?7:job==='narrow'?1.75:3.5)/(1000*R);
 const near=new Int16Array(n).fill(-1),best=new Float64Array(n).fill(Math.cos(radius));
 const ax=[e,up,side].map(t=>rotate(invQ,t));
 const targets=lines.map(({theta},i)=>{
  const z=theta*rad,az=i*2*pi/n;
  return add(scale(ax[0],cos(z)),scale(add(scale(ax[1],cos(az)),scale(ax[2],sin(az))),sin(z)));
 });
 for(let k=0;k<standard.length;k++){
  const m=standard[k];
  if(Math.abs(dot(ax[0],m))>.8)continue;
  const a=Math.atan2(dot(ax[2],m),dot(ax[1],m))*n/(2*pi);
  for(let j=Math.ceil(a-radius*n/pi);j<=Math.floor(a+radius*n/pi);j++){
   const i=(j+n)%n,d=dot(m,targets[i]);
   if(d>best[i]){near[i]=k;best[i]=d;}
  }
 }
`;
const patch=`
  const gap=near[i]<0,r=rows[i],wall=r.wallMps/speed;
  const local=2*R*speed*(1-wall)/1.5e-5;
  const transit=R*(87-48)*rad/(speed*(1.5-wall));
  const f=job==='instant'?0:exp(-dt/transit);
  const alpha=f*(old[i][3]??0)+(1-f)*Number(gap);
  const x=Math.max(0,Math.min(1,(local-75000)/100000));
  const gamma=f*(old[i][4]??0)+(1-f)*x*x*(3-2*x);
  next[i].push(alpha,gamma);
  const clean=87+33*gamma+Math.asin(wall/1.5)/rad;
  const freeWeight=job==='upstream'?alpha*(1-next[i][0]):alpha;
  const b=th+freeWeight*(clean-th);
  const g=R*length(cross(w,e))/(.2*speed)*cos(2*pi*i/n);
  const cpLoad=z=>lookup(z,2)+g*lookup(z,3);
  const before=cpLoad(th),after=cpLoad(b);
  // Separate sensitivity test: attached potential-flow strip vs Cp=-0.4 plateau.
  const alt=before+strip(b,-.4)-strip(th,-.4);
  logs.push([th,b,dir[1],before,after,alt,+gap,gamma,alpha,near[i]<0?0:1+Math.floor(near[i]/8)]);
  pressure=add(pressure,scale(dir,after));
`;
const marker=' for(let i=0;i<n;i++){\\n  const {dir,theta,load,k,lock}=lines[i];'.replace('\\n','\n');
if(!s.includes(marker))throw Error('loop changed');
s=s.replace(marker,inject+marker).replace(old,patch);
const {cycle,G,assert,row,initial,flow,advance,Y,Z,pi,scale,rad,cos,sin,P,align,add,R,mean,stats,n}=
 new Function('require','__dirname','lookup','job',s+'n=96;return {cycle,G,assert,row,initial,flow,advance,Y,Z,pi,scale,rad,cos,sin,P,align,add,R,mean,stats,n}')(require,__dirname,lookup,job);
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


if(job==='rotation'){
 row('S','seams','axis','phase0','mean_CL_lab','mean_sep_spin','gap_pct');
 const U=140000*1.5e-5/(2*R),Q=.5*1.225*U**2*pi*R**2,m=720;
 for(const S of [.10,.15])for(const j of [2,4]){
  const baseline=[];
  for(const [sign,shift] of [[1,0],[1,180],[-1,0]]){
   const axis=[sign,0,0],w=scale(axis,S*U/R),v=scale(Z,U);
   let q=advance(align(j===2?G.two:G.four,[1,0,0]),Z,sign===1?0:pi);
   const a=[];let state=initial();
   for(let i=-m;i<m;i++){
    const f=flow(v,advance(q,axis,(i+.5+shift)*2*pi/m),w,.722,state,2*pi*R/(S*U*m),'full');
    state=f.next;
    if(i>=0){
     const t=f.logs[0],b=f.logs[n/2];
     a.push([f.y/Q,t[1]-b[1],t[6]*b[6]]);
     if(sign===1&&!shift)baseline.push(f.y/Q);
     else assert(Math.abs(f.y/Q-sign*baseline[(i+shift)%m])<1e-6);
    }
   }
   row(S,j,sign,shift*360/m,...[0,1,2].map(k=>mean(a.map(z=>z[k]))*(k===2?100:1)));
  }
 }
}else if(job!=='holdout'){
 const m=job==='fine'?1440:720,cfd=job==='aoki',phase=job==='phase';
 if(phase)row('S','seams','phase','top_pair','bottom_pair','top_gamma','bottom_gamma','top_gap_memory','bottom_gap_memory','sep_off','sep_on','CL_off','CL_on');
 else row('Re','S','seams','steps','mode','sep_deg','sep_negative_pct','gap_pct','sep_gap','sep_other','top_gamma_gap','bottom_gamma_gap','CL','min_N','max_N','negative_ms','CL_gap','CL_other','exits');
 const grid=cfd?[2*R*150/3.6/1.5e-5]:job==='matched'?[2*R*34.9/1.5e-5]:['wide','narrow','instant', 'phase'].includes(job)?[140000]:[140000,144000];
 for(const re of grid){
 const U=re*1.5e-5/(2*R),Q=.5*1.225*U**2*pi*R**2;
 for(const S of cfd?[R*1100*pi/30/U]:job==='grid'?[.05,.10,.11,.12,.13,.14,.15,.20]:[.10,.15])for(const j of [2,4]){
  const rpm=S*U/R*30/pi;
  const a=cycle(j===2?G.two:G.four,m,'full',rpm,U).map(f=>{
   const t=f.logs[0],b=f.logs[n/2],cl=[3,4,5].map(k=>2*mean(f.logs.map(z=>z[k]*z[2])));
   assert(Math.abs(cl[1]*Q-f.y)<1e-9);
   return {t,b,cl,gap:t[6]&&b[6],sep:[t[0]-b[0],t[1]-b[1]]};
  });
  if(phase){
   a.forEach(({t,b,cl,sep},i)=>{if(i%8===0)row(S,j,(i+.5)*360/m,t[9],b[9],t[7],b[7],t[8],b[8],...sep,cl[0],cl[1]);});
   continue;
  }
  const gap=a.filter(z=>z.gap),other=a.filter(z=>!z.gap),avg=(d,fn)=>d.length?mean(d.map(fn)):null;
  const exits=a.filter((z,i)=>z.gap&&!a[(i+m-1)%m].gap).length;
  for(const [k,name] of ['off','on','strip'].entries()){
   const sep=z=>z.sep[+!!k],lift=z=>z.cl[k],F=a.map(z=>Q*lift(z));
   row(re,S,j,m,name,avg(a,sep),100*mean(a.map(z=>+(sep(z)<0))),100*gap.length/m,avg(gap,sep),avg(other,sep),avg(gap,z=>z.t[7]),avg(gap,z=>z.b[7]),avg(a,lift),Math.min(...F),Math.max(...F),stats(F,rpm)[4],avg(gap,lift),avg(other,lift),exits);
  }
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
