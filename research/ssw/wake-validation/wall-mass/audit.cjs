'use strict';
// Single-phase D3Q19 BGK, lattice units. Run one case per process.
const assert=require('node:assert/strict');
const [D,s,L,Re,exact=0,curved=1,fix=0]=process.argv.slice(2).map(Number);
const R=D/2,run20=Re===20,nu=run20?.05*D/Re:1/6,U=nu*Re/D,tau=.5+3*nu,om=s*U/R;
const V=run20||s===0?U:0;
const nx=(run20?6:L)*D,ny=L*D,nz=ny,N=nx*ny*nz,plane=nx*ny,center=Array(3).fill(ny/2-.5);
const A=Math.PI*R*R,Q=.5*U*U,steps=run20?Math.round(6*D/U):Math.round(3*D*D/nu);
const C=[[0,0,0]];
for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)for(let k=-1;k<=1;k++)
 if(i*i+j*j+k*k<=2&&(i||j||k))C.push([i,j,k]);
const W=C.map(([x,y,z])=>[1/3,1/18,1/36][x*x+y*y+z*z]);
const off=C.map(([x,y,z])=>x+nx*y+plane*z),opp=off.map(v=>off.indexOf(-v));
const far=C.map(([x],q)=>W[q]*(1+3*x*V+4.5*(x*V)**2-1.5*V*V));
let f=new Float64Array(N*19),g=new Float64Array(N*19);
const solid=new Uint8Array(N),links=[],boundary=[];
for(let z=0;z<nz;z++)for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){
 const i=x+nx*y+plane*z;
 solid[i]=+((x-center[0])**2+(y-center[1])**2+(z-center[2])**2<R*R);
 f.set(far,19*i);
 if(!x||!y||!z||x===nx-1||y===ny-1||z===nz-1)boundary.push(i);
}
for(let i=0;i<N;i++)if(!solid[i])for(let q=1;q<19;q++)if(solid[i+off[q]]){
 const [a,b,c]=C[q],x=i%nx-center[0],y=Math.floor(i/nx)%ny-center[1],z=Math.floor(i/plane)-center[2];
 const P=a*a+b*b+c*c,B=x*a+y*b+z*c,H=x*x+y*y+z*z-R*R;
 const root=(-B-Math.sqrt(B*B-P*H))/P;
 assert(root>0&&root<1);
 const d=curved?root:.5,X=x+d*a,Y=y+d*b;
 if(d<.5)assert(solid[i-off[q]]===0);
 links.push([19*i+q,19*i+opp[q],6*W[q]*om*(-a*Y+b*X),a,b,c,X,Y,z+d*c,d,19*off[q]]);
}
// Generate an unrolled pull/collide loop from the stencil, no user code.
let body='for(let z=1;z<nz-1;z++)for(let y=1;y<ny-1;y++)for(let i=19*(1+nx*y+plane*z),end=i+19*(nx-2);i<end;i+=19){if(solid[i/19])continue;';
const vars=off.map((_,j)=>'v'+j);
off.forEach((v,j)=>body+='const v'+j+'=f[i-('+(19*v-j)+')];');
body+='const rho='+vars.join('+')+';if(!(rho>0))throw Error("density");';
for(let k=0;k<3;k++)body+='const u'+k+'=(0'+C.map((c,j)=>c[k]?(c[k]>0?'+':'-')+vars[j]:'').join('')+')/rho;';
body+='const m=1-1.5*(u0*u0+u1*u1+u2*u2);';
C.forEach((c,j)=>{
 const dot=c.map((a,k)=>a?(a>0?'+':'-')+'u'+k:'').join('');
 body+='{const d=3*(0'+dot+');g[i+'+j+']=v'+j+'+('+W[j]+'*rho*(m+d+.5*d*d)-v'+j+')/'+tau+';}';
});
// Optional Stokes Dirichlet far data. Both buffers retain the same boundary.
if(exact){
 assert(!run20);
 for(const i of boundary){
  const x=i%nx-center[0],y=Math.floor(i/nx)%ny-center[1],z=Math.floor(i/plane)-center[2];
  const r=Math.hypot(x,y,z),b=R/r;
  const a=V*(1-.75*b-.25*b**3),k=.75*V*x/(r*r)*(b**3-b);
  const u=a+k*x-om*y*b**3,v=k*y+om*x*b**3,w=k*z;
  const rho=1-4.5*nu*V*R*x/r**3;
  for(let q=0;q<19;q++){
   const c=C[q],d=u*c[0]+v*c[1]+w*c[2];
   f[19*i+q]=g[19*i+q]=rho*W[q]*(1+3*d+4.5*d*d-1.5*(u*u+v*v+w*w));
  }
 }
}
body+='if(!('+vars.map((_,j)=>'g[i+'+j+']>=0').join('&&')+'))throw Error("negative or NaN")';
function mass(){
 let m=0,err=0;
 for(let i=0;i<N;i++)if(!solid[i])for(let q=0;q<19;q++){const y=f[19*i+q]-err,t=m+y;err=(t-m)-y;m=t;}
 return m;
}
assert(curved===1);
const inside=[],outside=[];
for(const i of boundary)for(let q=1;q<19;q++){
 const [x,y,z]=C[q],a=i%nx+x,b=Math.floor(i/nx)%ny+y,c=Math.floor(i/plane)+z;
 if(a>0&&a<nx-1&&b>0&&b<ny-1&&c>0&&c<nz-1){
  outside.push(i*19+q);inside.push((i+off[q])*19+opp[q]);
 }
}
const src=Int32Array.from(outside),dst=Int32Array.from(inside);
const nodes=[...new Set(links.map(l=>Math.floor(l[0]/19)))];
const sum=new Float64Array(N),byLink=new Float64Array(links.length);
let outer=0,positive=0,negative=0,repair=0,minRest=1,raw=0,dp=0,dt=0,maxLocal=0;
const before=new Float64Array(19),initial=mass();
let net=0,peak=0,last=0;
const run=new Function('f','g','nx','ny','nz','plane','solid',body+'}');
function step(measure=false){
 let fx=0,fy=0,fz=0,tz=0,leak=0,id=0;
 for(const [i,j,k,a,b,c,x,y,z,d,stride] of links){
  // k uses rho_ref=1. Store reflected link in the solid ghost population.
  const out=f[i],back=d<.5?2*d*out+(1-2*d)*f[i-stride]-k:(out+(2*d-1)*f[j]-k)/(2*d);
  assert(back>=0&&Number.isFinite(back));
  leak+=back-out;
  if(!measure){
   byLink[id++]+=back-out;
   sum[Math.floor(i/19)]+=back-out;
   if(back>out)positive+=back-out;else negative+=back-out;
  }
  f[j+19*(a+b*nx+c*plane)]=back;
  const h=out+back;fx+=a*h;fy+=b*h;fz+=c*h;tz+=(x*b-y*a)*h;
 }
 if(measure)return [fx,fy,fz,tz/R].map(x=>x/(Q*A));
 raw+=leak;
 let correction=0;
 for(const i of nodes){
  const p=i*19;
  if(fix){
   for(let j=0;j<19;j++)before[j]=f[p+j];
   f[p]-=sum[i];
   correction+=f[p]-before[0];
   // Audit actual population edits before streaming/collision.
   let u=0,v=0,w=0;
   for(let j=0;j<19;j++){
    const df=f[p+j]-before[j];
    u+=df*C[j][0];v+=df*C[j][1];w+=df*C[j][2];
   }
   const x=i%nx-center[0],y=Math.floor(i/nx)%ny-center[1],z=Math.floor(i/plane)-center[2];
   dp+=Math.abs(u)+Math.abs(v)+Math.abs(w);
   dt+=Math.abs(y*w-z*v)+Math.abs(z*u-x*w)+Math.abs(x*v-y*u);
  }
  minRest=Math.min(minRest,f[p]);assert(f[p]>=0);
  maxLocal=Math.max(maxLocal,Math.abs(sum[i]));sum[i]=0;
 }
 repair+=correction;leak+=correction;
 let flux=0;
 for(let l=0;l<src.length;l++)flux+=f[src[l]]-f[dst[l]];
 outer+=flux;
 last=leak;net+=leak;peak=Math.max(peak,Math.abs(leak));
 run(f,g,nx,ny,nz,plane,solid);
 if(!exact)for(const i of boundary)g.set(far,i*19);
 const tmp=f;f=g;g=tmp;
 return [fx,fy,fz,tz/R].map(x=>x/(Q*A));
}
function sample(n,h){
 const xyz=n.map((v,k)=>center[k]+(R+h)*v),lo=xyz.map(Math.floor),r=xyz.map((v,k)=>v-lo[k]);
 let rho=0,u=[0,0,0];
 for(let j=0;j<8;j++){
  const d=[j&1,(j>>1)&1,j>>2],i=lo[0]+d[0]+nx*(lo[1]+d[1])+plane*(lo[2]+d[2]);
  assert(solid[i]===0);
  const a=d.reduce((b,v,k)=>b*(v?r[k]:1-r[k]),1);
  for(let q=0;q<19;q++){
   const v=a*f[i*19+q];rho+=v;
   for(let k=0;k<3;k++)u[k]+=C[q][k]*v;
  }
 }
 return [(rho-1)/(3*Q),...u.map(v=>v/rho)];
}
function surface(nz,h,order){
 const p=[0,0,0],v=[0,0,0],wt=2/(nz*nz);let torque=0;
 for(let j=0;j<nz;j++)for(let l=0;l<2*nz;l++){
  const z=2*(j+.5)/nz-1,r=Math.sqrt(1-z*z),a=Math.PI*l/nz,n=[r*Math.cos(a),r*Math.sin(a),z];
  const wall=[-om*R*n[1],om*R*n[0],0];
  const t=[0,0,0];let cp=0;
  for(let i=0;i<order;i++){
   const d=h+i,q=sample(n,d);
   let w=1;
   for(let j=0;j<order;j++)if(i!==j)w*=(h+j)/(j-i);
   cp+=w*q[0];
   for(let k=0;k<3;k++)t[k]+=w*nu/Q*(q[k+1]-(1+d/R)*wall[k])/d;
  }
  const normal=t.reduce((a,b,k)=>a+b*n[k],0),shear=t.map((x,k)=>x-normal*n[k]);
  for(let k=0;k<3;k++){p[k]-=cp*n[k]*wt;v[k]+=shear[k]*wt}
  torque+=(n[0]*shear[1]-n[1]*shear[0])*wt;
 }
 return [nz,h,order,p[0],v[0],p[1],v[1],torque];
}

// Closed Cartesian control box: incoming minus outgoing link momentum,
// minus the change in stored fluid momentum. The box encloses all wall links.
function box(flux){
 const a=Math.ceil(R+2),B=[0,0,0,0,0],M=[0,0,0,0,0];
 for(let z=-a+.5;z<a;z++)for(let y=-a+.5;y<a;y++)for(let x=-a+.5;x<a;x++){
  const i=x+center[0]+nx*(y+center[1])+plane*(z+center[2]);
  if(solid[i])continue;
  M[4]+=f[19*i];
  for(let q=1;q<19;q++){
   const [u,v,w]=C[q],p=f[19*i+q],vec=[u,v,w,(x*v-y*u)/R];
   M[4]+=p;
   for(let k=0;k<4;k++)M[k]+=p*vec[k];
   if(flux&&Math.max(Math.abs(x+u),Math.abs(y+v),Math.abs(z+w))>a){
    const back=f[19*(i+off[q])+opp[q]];
    B[4]+=back-p;
    for(let k=0;k<4;k++)B[k]-=(p+back)*vec[k];
   }
  }
 }
 return {B,M};
}
const history=[];
for(let i=1;i<=steps;i++){
 const F=step();
 if(i%(steps/6)===0)history.push([i,...F]);
}
const me=step(true),geo=[];
for(const [i,j,k,a,b,c,x,y,z] of links){
 geo.push(Math.hypot(x,y,z)/R);
}
const gmean=geo.reduce((a,b)=>a+b)/geo.length;
const geom=[Math.cbrt(solid.reduce((x,y)=>x+y)/(4*Math.PI/3))/R,Math.min(...geo),gmean,Math.max(...geo)];
const surfs=D>8?[surface(24,1.5,2),surface(48,1.5,2),surface(48,1.5,3),surface(48,2,3)]:[surface(24,1.5,2),surface(24,1.5,3),surface(24,1.75,2),surface(48,1.75,2),surface(48,1.75,3),surface(48,2,3)];
const balance=[links.length,links.filter(l=>l[9]<.5).length,initial,net,peak,last,mass()-initial];
const audit=[src.length,positive,negative,raw,repair,outer,balance[6]-outer-net,dp,dt,minRest,maxLocal,Math.min(...byLink),Math.max(...byLink),byLink.reduce((a,b)=>a+b,0)];
if(process.env.LINKS==='1')byLink.forEach((v,i)=>console.error(i,Math.floor(links[i][0]/19),links[i][0]%19,v));
const t0=box(true);step();const t1=box(false);
balance.push(t1.M[4]-t0.M[4]-t0.B[4]-last);
const cv=t0.B.slice(0,4).map((x,k)=>(x-(t1.M[k]-t0.M[k]))/(Q*A));
const mismatch=Math.max(...me.map((x,k)=>Math.abs(x-cv[k])));
assert(mismatch<1e-6);
assert([...balance,...me,...surfs.flat()].every(Number.isFinite));
console.log(JSON.stringify({D,s,L,Re,exact,curved,fix,audit,balance,steps,U,geom,me,history,surfs,cv,mismatch}));
