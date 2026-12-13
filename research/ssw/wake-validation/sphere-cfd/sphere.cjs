'use strict';
// Single-phase D3Q19 BGK, lattice units. Run one case per process.
const assert=require('node:assert/strict');
const D=+(process.argv[2]||10),s=+(process.argv[3]||0),T=+(process.argv[4]||6);
const U=.05,Re=20,R=D/2,nu=U*D/Re,tau=.5+3*nu,om=s*U/R;
const nx=6*D,ny=4*D,nz=ny,N=nx*ny*nz,plane=nx*ny,center=[2*D-.5,2*D-.5,2*D-.5];
const A=Math.PI*R*R,Q=.5*U*U,steps=Math.round(T*D/U);
const C=[[0,0,0]];
for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)for(let k=-1;k<=1;k++)
 if(i*i+j*j+k*k<=2&&(i||j||k))C.push([i,j,k]);
const W=C.map(([x,y,z])=>[1/3,1/18,1/36][x*x+y*y+z*z]);
const off=C.map(([x,y,z])=>x+nx*y+plane*z),opp=off.map(v=>off.indexOf(-v));
const far=C.map(([x],q)=>W[q]*(1+3*x*U+4.5*(x*U)**2-1.5*U*U));
let f=new Float64Array(N*19),g=new Float64Array(N*19);
const solid=new Uint8Array(N),links=[],boundary=[];
for(let z=0;z<nz;z++)for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){
 const i=x+nx*y+plane*z;
 solid[i]=+((x-center[0])**2+(y-center[1])**2+(z-center[2])**2<R*R);
 f.set(far,19*i);
 if(!x||!y||!z||x===nx-1||y===ny-1||z===nz-1)boundary.push(i);
}
for(let i=0;i<N;i++)if(!solid[i])for(let q=1;q<19;q++)if(solid[i+off[q]]){
 const [a,b,c]=C[q],x=i%nx-center[0]+a/2,y=Math.floor(i/nx)%ny-center[1]+b/2;
 links.push([19*i+q,19*i+opp[q],6*W[q]*om*(-a*y+b*x),a,b,c,x,y]);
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
const run=new Function('f','g','nx','ny','nz','plane','solid',body+'}');
function step(measure=false){
 let fx=0,fy=0,fz=0,tz=0;
 for(const [i,j,k,a,b,c,x,y] of links){
  // k uses rho_ref=1. Store reflected link in the solid ghost population.
  const out=f[i],back=out-k;
  f[j+19*(a+b*nx+c*plane)]=back;
  const h=out+back;fx+=a*h;fy+=b*h;fz+=c*h;tz+=(x*b-y*a)*h;
 }
 run(f,g,nx,ny,nz,plane,solid);
 for(const i of boundary)g.set(far,i*19);
 const tmp=f;f=g;g=tmp;
 return [fx,fy,fz,tz/R].map(x=>x/(Q*A));
}
function sample(n,h){
 const xyz=n.map((v,k)=>center[k]+(R+h)*v),lo=xyz.map(Math.floor),r=xyz.map((v,k)=>v-lo[k]);
 let rho=0,u=[0,0,0];
 for(let j=0;j<8;j++){
  const d=[j&1,(j>>1)&1,j>>2],i=lo[0]+d[0]+nx*(lo[1]+d[1])+plane*(lo[2]+d[2]);
  assert(!solid[i]);
  const a=d.reduce((b,v,k)=>b*(v?r[k]:1-r[k]),1);
  for(let q=0;q<19;q++){
   const v=a*f[i*19+q];rho+=v;
   for(let k=0;k<3;k++)u[k]+=C[q][k]*v;
  }
 }
 return [(rho-1)/(3*Q),...u.map(v=>v/rho)];
}
function surface(h,order=2){
 const p=[0,0,0],v=[0,0,0],rows=[];
 let torque=0;
 for(let j=0;j<24;j++)for(let l=0;l<48;l++){
  const z=(j+.5)/12-1,r=Math.sqrt(1-z*z),a=2*Math.PI*l/48,n=[r*Math.cos(a),r*Math.sin(a),z];
  const wall=[-om*R*n[1],om*R*n[0],0],near=sample(n,h),farther=sample(n,h+1);
  const cp=near[0]+h*(near[0]-farther[0]);
  // Tangential derivative in rigidly rotating frame, one-sided estimate.
  const t=n.map((x,k)=>{
   const d1=(near[k+1]-(1+h/R)*wall[k])/h;
   const d2=(farther[k+1]-(1+(h+1)/R)*wall[k])/(h+1);
   return nu/Q*(order===1?d1:(h+1)*d1-h*d2);
  });
  const normal=t.reduce((a,b,k)=>a+b*n[k],0),shear=t.map((a,k)=>a-normal*n[k]);
  for(let k=0;k<3;k++){p[k]-=cp*n[k]/288;v[k]+=shear[k]/288}
  torque+=(n[0]*shear[1]-n[1]*shear[0])/288;
  if(j===12&&l%2===0)rows.push([l*7.5,z,cp,...shear,...wall]);
 }
 return {h,order,p,v,sum:p.map((a,k)=>a+v[k]),torque,rows};
}
const start=performance.now(),series=[];
let acc=[0,0,0,0],block=Math.round(.5*D/U);
for(let i=1;i<=steps;i++){
 const b=step();for(let k=0;k<4;k++)acc[k]+=b[k]/block;
 if(i%block===0){series.push([i*U/D,...acc]);acc=[0,0,0,0]}
}
const seconds=(performance.now()-start)/1000;
let min=Infinity,max=0;
for(let i=0;i<N;i++)if(!solid[i]){
 let rho=0;for(let q=0;q<19;q++)rho+=f[19*i+q];min=Math.min(min,rho);max=Math.max(max,rho)
}
assert(min>.8&&max<1.2);
console.log(JSON.stringify({D,s,T,Re,U,N,nu,tau,steps,seconds,min,max,series,last:step(true),surface:[surface(1.5),surface(2),surface(1.5,1)]}));
