// Executed immediately before the extra control-volume step.
function unit(x){const r=Math.hypot(...x);return x.map(a=>a/r)}
function dot(x,y){return x.reduce((t,a,i)=>t+a*y[i],0)}
function geoAt(x){
 const lo=x.map(a=>Math.floor(a-.5)+.5),g=[0,0,0];let val=0;
 for(let j=0;j<8;j++){
  const d=[j&1,j>>1&1,j>>2],y=lo.map((a,i)=>a+d[i]);
  const w=y.map((a,i)=>1-Math.abs(a-x[i])),b=Math.hypot(...y)-R;
  val+=b*w[0]*w[1]*w[2];
  for(let i=0;i<3;i++)g[i]+=b*(2*d[i]-1)*w[(i+1)%3]*w[(i+2)%3];
 }
 return [val,unit(g)];
}
function analytic(x){
 const r=Math.hypot(...x),b=R/r,a=V*(1-.75*b-.25*b**3),k=.75*V*x[0]/(r*r)*(b**3-b);
 return [-1.5*nu*V*R*x[0]/r**3/Q,a+k*x[0]-om*x[1]*b**3,k*x[1]+om*x[0]*b**3,k*x[2]];
}
const patches=[];
for(let j=0;j<48;j++)for(let l=0;l<96;l++){
 const z=2*(j+.5)/48-1,r=Math.sqrt(1-z*z),phi=Math.PI*l/48,n=[r*Math.cos(phi),r*Math.sin(phi),z];
 let low=R-.5,high=R;
 for(let k=0;k<35;k++){
  const mid=(low+high)/2;
  if(geoAt(n.map(v=>mid*v))[0]>0)high=mid;else low=mid;
 }
 const [v,m]=geoAt(n.map(v=>low*v));
 assert(Math.abs(v)<1e-9);
 patches.push([n,low,m]);
}
function compare(src,point,normal){
 let px=0,vx=0,py=0,vy=0,tz=0,local=0;
 for(const [n,r,m] of patches){
  const b=normal?n:m,x=n.map(v=>v*(point?R:r)),t=[0,0,0];
  let cp=0;
  for(const [d,w] of [[2,6],[3,-8],[4,3]]){
   const y=x.map((v,i)=>v+d*b[i]),wall=[-om*y[1],om*y[0],0];
   let q;
   if(src==='CFD')q=sample(y.map(v=>v/(R+d)),d);
   else if(src==='analytic')q=analytic(y);
   else{
    const u=y.map(v=>v/Math.hypot(...y)),h=Math.hypot(...y)-R;
    const rot=[-om*u[1],om*u[0],0];
    q=[analytic(u.map(v=>R*v))[0],...wall.map((v,i)=>v+h*(1.5*V/R*((i===0?1:0)-u[0]*u[i])-3*rot[i]))];
   }
   cp+=w*q[0];
   for(let i=0;i<3;i++)t[i]+=w*nu/Q*(q[i+1]-wall[i])/d;
  }
  const a=dot(t,b),f=t.map((v,i)=>v-(cp+a)*b[i]);
  px-=cp*b[0];py-=cp*b[1];vx+=t[0]-a*b[0];vy+=t[1]-a*b[1];
  tz+=n[0]*f[1]-n[1]*f[0];
  if(!run20){
   const ref=[1.5*V/R+3*om*n[1],-3*om*n[0],0];
   local+=f.reduce((s,v,i)=>s+(v-ref[i]*nu/Q)**2,0);
  }
 }
 return [src,point,normal,...[px,vx,py,vy,tz].map(v=>4*v/patches.length),run20?null:Math.sqrt(local/patches.length)];
}
const audit=[];
for(const src of run20?['CFD']:['linear','analytic','CFD'])for(const p of [0,1])for(const n of [0,1])audit.push(compare(src,p,n));
const stats=[Math.sqrt(patches.reduce((a,[n,r])=>a+(r-R)**2,0)/patches.length),
 Math.sqrt(patches.reduce((a,[n,r,m])=>a+Math.acos(Math.min(1,dot(n,m)))**2,0)/patches.length)*180/Math.PI];
const orig=surfs.at(-1);
for(let i=0;i<5;i++)assert(Math.abs(orig[i+3]-audit.at(-1)[i+3])<1e-7);
console.log(JSON.stringify({D,s,Re,audit,stats,me}));
