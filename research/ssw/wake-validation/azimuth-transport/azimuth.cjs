/* Experimental sector pressure model, not CFD or fitted to Looper.
 * e along motion relative to air; theta=0 upstream, t is local azimuth.
 * Potential external speed 1.5 U sin(theta); subtract wall speed along the meridian.
 * Independent local upstream transition and near-separation forcing. Integrate model pressure,
 * subtract smooth rotating reference to avoid re-adding the legacy drag and Magnus.
 */
(function(root){
'use strict';
const PI=Math.PI, TAU=2*PI, rad=PI/180, nu=1.50e-5;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const smooth=(a,b,x)=>{let t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
const bell=(x,c,s)=>Math.exp(-.5*((x-c)/s)**2);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm=a=>Math.hypot(...a),scale=(a,x)=>a.map(v=>v*x),unit=a=>scale(a,1/norm(a));
const add=(a,b)=>a.map((v,i)=>v+b[i]);
function rotate(q,v){const a=q.slice(0,3),t=scale(cross(a,v),2);return add(v,add(scale(t,q[3]),cross(a,t)))}
const kernels=new Map();
function basis(n){
 if(!kernels.has(n))kernels.set(n,Array.from({length:n},(_,i)=>[Math.cos(TAU*i/n),Math.sin(TAU*i/n)]));
 return kernels.get(n)
}
function integral(theta){
 const sn=Math.sin(theta), s=sn*sn;
 const j2=.5*theta-.25*Math.sin(2*theta),j4=.375*theta-.25*Math.sin(2*theta)+Math.sin(4*theta)/32;
 const cp=1-2.25*s;
 return [.5*s-.5625*s*s-.5*cp*s, j2-2.25*j4+cp*(PI/2-j2)];
}
function evaluate({v,w,q,h,entrainment=.5,R=.0366,rho=1.225,samples,sectors=24,details=false}){
 const U=norm(v), re=2*R*U/nu;
 if(!(U>1e-8&&h>0)||!samples?.length)return {force:[0,0,0],re,rows:[]};
 if(!Number.isInteger(sectors)||sectors<12||sectors>96||sectors%2)throw RangeError('sectors must be even, 12–96');
 const inv=[-q[0],-q[1],-q[2],q[3]];
 const e=rotate(inv,scale(v,1/U)), spin=rotate(inv,w);
 // A deterministic ball-local azimuth reference preserves covariance even at 0 RPM.
 const seeds=[[1,0,0],[0,1,0],[0,0,1]].sort((a,b)=>Math.abs(dot(a,e))-Math.abs(dot(b,e)));
 const sw=cross(spin,e),u=unit(norm(sw)>1e-6?sw:cross(seeds[0],e)), b=cross(e,u), hM=h*.001;
 const base=new Float64Array(sectors), dw=new Float64Array(sectors), trip=new Float64Array(sectors), shed=new Float64Array(sectors);
 const dirs=[];
 const angular=basis(sectors);
 for(let i=0;i<sectors;i++){
  const [c,s]=angular[i], t=add(scale(u,c),scale(b,s));
  dirs.push(t);
  dw[i]=R*dot(spin,cross(e,t));
  // Closure hypothesis: local shell speed changes transition tendency and clean separation.
  const reLoc=re*clamp(1-dw[i]/(1.5*U),.35,1.7);
  base[i]=(83+37*smooth(80000,215000,reLoc))*rad;
 }
 if(!(entrainment>=0 && entrainment<=1))throw RangeError('entrainment outside [0,1]');
 const axialOmega=dot(spin,e);
 const nScale=sectors/samples.length;
 // Fixed physical angular width, independent of chosen sector count. Normalize each mark's
 // azimuthal coverage before evaluating a nonlinear boundary-layer response.
 const kernelSpan=sectors/9; // 40 degrees (on each side)
 for(const n of samples){
  const cos=clamp(dot(n,e),-1,1);
  const sa=Math.sqrt(Math.max(0,1-cos*cos));
  const taper=smooth(.03,.30,sa);
  if(taper===0)continue;
  const angle=Math.acos(cos), forward=1.5*U*sa;
  let phi=Math.atan2(dot(n,b),dot(n,u));
  if(entrainment>0){
   // n = cos(theta)e + sin(theta)t. Project omega x (R n) onto e x t.
   // Air is assumed to carry a fraction of the local wall speed in azimuth.
   // Frozen initial azimuth, meridional transit speed U. End at the clean
   // separation estimate. Do not advect marks already past that angle.
   const t=add(scale(u,Math.cos(phi)),scale(b,Math.sin(phi)));
   const wall=R*dot(spin,cross(e,t));
   const end=(83+37*smooth(80000,215000,re*clamp(1-wall/(1.5*U),.35,1.7)))*rad;
   if(angle<end){
    const shift=entrainment*R/U*(axialOmega*(end-angle)
      -dot(spin,t)*Math.log(Math.sin(end)/sa));
    phi+=shift;
   }
  }
  const x=phi*sectors/TAU;
  const lo=Math.ceil(x-kernelSpan),hi=Math.floor(x+kernelSpan), weights=[];
  let sum=0;
  for(let j=lo;j<=hi;j++){
   const l=Math.abs(j-x)/kernelSpan, k=1-l, f=k*k*k*k*(1+4*l);
   weights.push(f);sum+=f;
  }
  const fore=bell(angle,48*rad,18*rad), weightScale=taper*nScale/sum;
  for(let j=lo;j<=hi;j++){
   const i=(j+sectors)%sectors, mix=weights[j-lo]*weightScale;
   const reK=Math.max(0,forward-dw[i])*hM/nu;
   const amount=mix*smooth(80,1900,reK);
   trip[i]+=amount*fore;
   shed[i]+=amount*bell(angle,base[i]-7*rad,13*rad)*smooth(-4*rad,9*rad,base[i]-angle);
  }
 }
 let ax=0, side=[0,0,0]; const rows=details?[]:null;
 for(let i=0;i<sectors;i++){
  const theta=clamp(base[i]+22*rad*(-Math.expm1(-trip[i]))-26*rad*(-Math.expm1(-shed[i])),70*rad,143*rad);
  const [a,b1]=integral(theta),[ar,br]=integral(base[i]);
  ax+=a-ar;side=add(side,scale(dirs[i],b1-br));
  if(rows)rows.push({deg:i*360/sectors,thetaDeg:theta/rad,baselineDeg:base[i]/rad,wallMps:dw[i],trip:trip[i],shed:shed[i]});
 }
 const k=-.5*rho*U*U*R*R*TAU/sectors;
 return {force:rotate(q,scale(add(scale(e,ax),side),k)),re,rows};
}
root.AzimuthSeparation=Object.freeze({evaluate,integral});
})(typeof window==='undefined'?globalThis:window);
