'use strict';
// Load the exact 108-pair geometry without running the earlier experiments.
const source=require('node:fs').readFileSync(__dirname+'/../stitch-lift/model.cjs','utf8');
const {P,G,standard,align,air,row,X,Y,Z,pi,rad,R,unit,cross,dot,length,scale,add,advance,assert}=
 new Function('require','__dirname',source.split('function lift(')[0]+
 'return {P,G,standard,align,air,row,X,Y,Z,pi,rad,R,unit,cross,dot,length,scale,add,advance,assert}')(require,__dirname);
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
function initial(){return Array.from({length:n},()=>[0,0,-1]);}
function flow(v,q,w,h,old,dt,mode){
 const speed=length(v),a=air(w,h,n),e=unit(v),up=unit(cross(w,e)),side=cross(e,up);
 const F=P.forces(v,q,{...a,seamOn:false});
 const rows=P.separation(v,q,a,true).rows;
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
  const load=k<0?free:strip(angles[k],cp)-strip(87,cp);
  pressure=add(pressure,scale(dir,load));
  if(i===0||i===n/2)logs.push(T,L,B,pin,end,k<0?0:1+Math.floor(k/8),k<0?0:angles[k]);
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
if(job==='grid'){
 row('sectors','seams','steps','mode','mean_N','min_N','max_N','negative_pct','negative_ms','below_minus_005_pct');
 for(n of [12,24,48,96])for(const [pole,num] of [[G.two,2],[G.four,4]]){
  for(const mode of n===24?['full','noRA','instantBL','static','free']:['full','variable'])
   row(n,num,720,mode,...stats(cycle(pole,720,mode).map(f=>f.y),1100));
 }
}
if(job==='test'||job==='trace'){
 if(job==='test')row('mode','seams','steps','rpm','mean_N','min_N','max_N','negative_pct','negative_ms','below_minus_005_pct');
 else row('seams','deg','lift_N',...['top','bottom'].flatMap(s=>['T','L','B','pin','end_deg','pair','lock_deg'].map(k=>s+'_'+k)));
 for(const [pole,num] of [[G.two,2],[G.four,4]]){
  for(const mode of job==='test'?['full','free','static','noRA','fast','slow','cp0']:['full']){
   const data=cycle(pole,360,mode);
   if(job==='trace'){data.forEach((d,i)=>row(num,i+.5,d.y,...d.logs));continue;}
   row(mode,num,360,1100,...stats(data.map(f=>f.y),1100));
   if(mode==='full'){
    row('plusLegacyDiagnostic',num,360,1100,...stats(data.map(f=>f.y+f.base),1100));
    for(const [m,rpm,U] of [[720,1100,U0],[1440,1100,U0],[360,1110,42]]){
     row(mode,num,m,rpm,...stats(cycle(pole,m,mode,rpm,U).map(d=>d.y),rpm));
    }
   }
  }
 }
}

if(job==='history'){
 n=96;
 row('seams','deg','lift_N',...['top','bottom'].flatMap(s=>['T','L','B','pin','end_deg','pair','lock_deg'].map(k=>s+'_'+k)));
 for(const [pole,num] of [[G.two,2],[G.four,4]]){
  const data=cycle(pole,1440,'full');
  data.forEach((d,i)=>{if(i%6===0)row(num,(i+.5)/4,d.y,...d.logs)});
 }
}
if(job==='fine'){
 n=96;
 row('sectors','seams','steps','mode','mean_N','min_N','max_N','negative_pct','negative_ms','below_minus_005_pct');
 for(const [pole,num] of [[G.two,2],[G.four,4]])for(const mode of ['full','free','static','noRA','instantBL'])for(const steps of mode==='full'?[360,1440]:[720])row(n,num,steps,mode,...stats(cycle(pole,steps,mode).map(f=>f.y),1100));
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
