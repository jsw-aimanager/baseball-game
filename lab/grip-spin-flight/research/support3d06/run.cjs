// node run.cjs > results.json. Synthetic static normal finite-layer sensitivity.
// Frozen 3D05 6aa4d7c56f08a792613e7ae67ab54f882471b54a. Uniform isotropic incompressible layer, rigid bond.
// Regimes of soft lubrication, JFM 2021 eq 2.5, doi 10.1017/jfm.2021.96.
// Use isotropy of planar surface Fourier modes, invert with radial Hankel J0.
// Half-space singular cell integral from 3D05; smooth difference at cell center
// (midpoint rule). K(r)=1/(pi E*)[1/r + int (B(t)-1)J0(tr/H)dt/H].
// Sensitivity only. No shear, skin ridges, curved bone or viscoelasticity.
const pi=Math.PI,side=.36,tol=1e-10,delta=.01
function P(x,y){
 const a=Math.abs(x),b=Math.abs(y)
 return x*y===0?0:Math.sign(x*y)*(a*Math.asinh(b/a)+b*Math.asinh(a/b))
}
// Smooth transform via angular representation of J0 and composite Simpson.
// tabulate once to rho=7. Angular average of cos transform. dt=1/24,
// t=0..20. Smooth tail B-1 decays exponentially. Crosscheck selected
// distances by doubling angular, radial and table resolution.
function transform(mult){
 const S=24*mult,T=20*S,D=1000*mult,C=96*mult
 const w=Float64Array.from({length:T+1},(_,i)=>{
  const t=i/S
  return ((Math.sinh(2*t)-2*t)/(Math.cosh(2*t)+2*t*t+1)-1)*(i===0||i===T?1:i%2?4:2)/(3*S)
 })
 const cosTable=Float64Array.from({length:7*D+2},(_,i)=>{
  let y=0
  for(let j=0;j<=T;j++)y+=w[j]*Math.cos(i*j/(D*S))
  return y
 })
 const tab=Float64Array.from({length:7*D+1},(_,i)=>{
  let y=0
  for(let j=0;j<C;j++){
   let x=i*Math.abs(Math.cos(j*pi/C)),k=Math.floor(x)
   y+=cosTable[k]+(x-k)*(cosTable[k+1]-cosTable[k])
  }
  return y/C
 })
 return rho=>{if(rho>6.99)throw Error('table');let x=rho*D,k=Math.floor(x);return tab[k]+(x-k)*(tab[k+1]-tab[k])}
}
const fn=transform(1),fine=transform(2)
const transformError=Math.max(...[0,.01,.3,.875,1.6,3.25,4.88,6.2].map(r=>Math.abs(fn(r)-fine(r))))
// D4 symmetry: each unknown represents all reflected and rotated cells.
// Every cell gap including unloaded region is checked by orbit. chi=sqrt(Rd)/H.
function grid(n,chi){
 const h=side/n,b=h/2,m=(n-1)/2,M=n*n,K=new Float64Array(M),inv=chi/Math.sqrt(delta)
 for(let k=0;k<M;k++){
  const x=k%n*h,y=Math.floor(k/n)*h
  K[k]=(P(x+b,y+b)-P(x-b,y+b)-P(x+b,y-b)+P(x-b,y-b)+h*h*inv*fn(Math.hypot(x,y)*inv))/pi
 }
 const orbits=[]
 for(let x=0;x<=m;x++)for(let y=0;y<=x;y++){
  const pts=[]
  for(const [a,b] of [[x,y],[y,x]])for(const u of [-a,a])for(const v of [-b,b])
   if(!pts.some(([i,j])=>i===u&&j===v))pts.push([u,v])
  orbits.push(pts)
 }
 const N=orbits.length,vec=()=>new Float64Array(N)
 const G=orbits.map(pts=>{
  const col=vec()
  for(let i=0;i<N;i++){
   const [x,y]=orbits[i][0]
   for(const [u,v] of pts)col[i]+=K[Math.abs(x-u)+n*Math.abs(y-v)]
  }
  return col
 })
 const p=vec(),g0=Float64Array.from(orbits,([[x,y]])=>(x*x+y*y)*h*h/2-delta),g=g0.slice()
  let sweep=0,change=Infinity
  while(sweep<2000&&change>=tol){
   change=0;sweep++
   for(let j=0;j<N;j++){
    const next=Math.max(0,p[j]-g[j]/G[j][j]),dp=next-p[j]
    if(!dp)continue
    p[j]=next;change=Math.max(change,Math.abs(dp))
    const col=G[j]
    for(let i=0;i<N;i++)g[i]+=col[i]*dp
   }
  }
 let F=0,cells=0,minP=Infinity,minGap=Infinity,comp=0,loadedGap=0,ghost=0,roundoff=0,edge=0
 const active=[]
 for(let i=0;i<N;i++){
  const [x,y]=orbits[i][0],count=orbits[i].length
  let gap=g0[i];for(let j=0;j<N;j++)gap+=G[j][i]*p[j] // stored by SOURCE columns; D4 orbit sizes differ
  minGap=Math.min(minGap,gap);minP=Math.min(minP,p[i]);roundoff=Math.max(roundoff,Math.abs(gap-g[i]))
  comp=Math.max(comp,Math.abs(gap*p[i]))
  if(gap>1e-10&&p[i]>0)ghost+=count
  if(p[i]>0){active.push([x,y,count,p[i],gap]);loadedGap=Math.max(loadedGap,Math.abs(gap))}
  if(p[i]>1e-8){cells+=count;if(x===m)edge+=count}
  F+=count*p[i]*h*h
 }
 const A=cells*h*h
 const feasible=change<tol&&minP>=0&&minGap>=-1e-10&&loadedGap<=1e-10&&comp<=1e-11&&!ghost&&!edge
 // Dimitriadis et al. PMC1302067 force-only expansion. No area inferred.
 const bond=1+chi*(1.133+chi*(1.283+chi*(.769+.0975*chi)))
 const slip=1+chi*(.884+chi*(.781+chi*(.386+.0048*chi)))
 return {n,chi,F,A,ratio:F/(4/3*delta**1.5),areaRatio:A/(pi*delta),bond,slip,feasible,sweep,change,roundoff,minGap,minP,loadedGap,comp,ghost,edge,active}
}
const prev=JSON.parse(require('fs').readFileSync(__dirname+'/../support3d05/results.json','utf8'))
const prior=prev.rows.find(r=>r.n===49&&r.delta===delta)
const nodes=Array.from({length:25},(_,i)=>grid(49,i/20))
const checks=[0,.25,.5,.75,1,1.2].map(x=>grid(33,x))
const ok=prev.solverOK&&transformError<1e-6&&[...checks,...nodes].every(x=>x.feasible)&&
 Math.abs(nodes[0].F/prior.F-1)<1e-6&&Math.abs(nodes[0].A-prior.A)<1e-12&&
 nodes.filter(z=>z.chi<=.25).every(z=>Math.abs(z.ratio/z.bond-1)<.01)
// Same low-load 30 degree calibration. Do not double count substrate support:
// E_layer*(f) = f / [4/3 sqrt(R30) d30(f)^1.5 C30(f)]. Freeze vs load,
// apply same function at 45 degrees. Force at reference depth solved
// implicitly; area at matched N from BEM active cells, not force correction.
// 30 degree pooled secant and 2mm/s empirical area are published fits.
// Do not extrapolate below .02N; classify out of domain. Original 20% gates.
const flat=[],R0=.0205
function curve(r,d,h){
 const x=Math.sqrt(r*d)/h*20,i=Math.floor(x),u=x-i
 if(i>=24)throw Error('range')
 return ['ratio','areaRatio'].map(k=>nodes[i][k]*(1-u)+nodes[i+1][k]*u)
}
const d30=f=>(f/(1+1.27*f)/(4/3*Math.sqrt(R0)*31000/.75))**(2/3)
const E=(f,h)=>f/(4/3*Math.sqrt(R0)*d30(f)**1.5*curve(R0,d30(f),h)[0])
function solve(lo,hi,f){
 if(Math.abs(f(lo))<1e-12)return lo
 if(Math.abs(f(hi))<1e-12)return hi
 if(f(lo)>0||f(hi)<0)return null
 for(let i=0;i<50;i++){const mid=(lo+hi)/2;if(f(mid)<0)lo=mid;else hi=mid}
 return (lo+hi)/2
}
// Record unvalidated diagnostics even if comparison against truncated expansion fails. No change to transfer gate.
if(nodes.every(z=>z.feasible))for(const h of [.0056,.0064,.0072])for(const z of prev.flat.filter(x=>x.primary)){
 const r=z.angle===30?R0:.0145,d=z.depthFit_m
 const compliance=x=>4/3*Math.sqrt(r)*x**1.5*curve(r,x,h)[0]
 const f=solve(.02,2,y=>y/E(y,h)-compliance(d))
 const D=solve(0,.002,x=>compliance(x)-z.N/E(z.N,h))
 const area=D===null?null:pi*r*D*curve(r,D,h)[1]*1e6
 const eF=f===null?null:f/z.N-1,eA=area===null?null:area/z.areaFit_mm2-1
 flat.push({h,angle:z.angle,N:z.N,d,chi:Math.sqrt(r*d)/h,dR:d/r,dh:d/h,
  E_star_Pa:E(z.N,h),f,D,area,eF,eA,priorForce:z.F,priorArea:z.area_mm2,refArea:z.areaFit_mm2,
  ok:f!==null&&area!==null&&Math.abs(eF)<=.2&&Math.abs(eA)<=.2})
}
console.log(JSON.stringify({ok,transformError,nodes,checks,flat,transfer:ok&&flat.every(z=>z.ok)}))
