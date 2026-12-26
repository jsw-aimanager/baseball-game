// node run.cjs > results.json. Frictionless elastic half-space, dimensionless R=E*=1.
// No measured skin or baseball simulation. Uniform rectangular pressure cells,
// collocation at cell centers; not a periodic FFT. No third-party solver code.
// Background: https://contactengineering.github.io/ContactMechanics/
// https://repository.tudelft.nl/file/File_439b9594-d544-4036-8320-9cd644cef27c#page=8
const pi=Math.PI,side=.36,ds=[.005,.010,.015],Nset=[17,33,49],tol=1e-10
function P(x,y){
 const a=Math.abs(x),b=Math.abs(y)
 return x*y===0?0:Math.sign(x*y)*(a*Math.asinh(b/a)+b*Math.asinh(a/b))
}
function grid(n){
 const h=side/n,N=n*n,b=h/2,vec=()=>new Float64Array(N)
 const K=vec(),r2=vec()
 for(let k=0;k<N;k++){
  const x=k%n*h,y=Math.floor(k/n)*h
  K[k]=(P(x+b,y+b)-P(x-b,y+b)-P(x+b,y-b)+P(x-b,y-b))/pi
  r2[k]=((k%n-(n-1)/2)**2+(Math.floor(k/n)-(n-1)/2)**2)*h*h
 }
 const G=Array.from({length:N},(_,j)=>{
  const x=j%n,y=Math.floor(j/n),col=vec()
  for(let i=0;i<N;i++)col[i]=K[Math.abs(i%n-x)+n*Math.abs(Math.floor(i/n)-y)]
  return col
 })
 const mid=r2.reduce((v,r)=>v+Math.max(.01-r/2,0)*h*h,0),k=(4/3)*.01**1.5/mid
 return ds.map(delta=>{
  const F0=4/3*delta**1.5,A0=pi*delta,p=vec(),g0=r2.map(r=>r/2-delta),g=g0.slice()
  let sweep=0,change=Infinity
  while(sweep<2000&&change>=tol){
   change=0;sweep++
   for(let j=0;j<N;j++){
    const next=Math.max(0,p[j]-g[j]/K[0]),dp=next-p[j]
    if(!dp)continue
    p[j]=next;change=Math.max(change,Math.abs(dp))
    const col=G[j]
    for(let i=0;i<N;i++)g[i]+=col[i]*dp
   }
  }
  let F=0,cells=0,localF=0,localCells=0,minP=Infinity,minGap=Infinity,comp=0,loadedGap=0,ghost=0,roundoff=0,edge=0
  const active=[]
  for(let i=0;i<N;i++){
   const local=k*Math.max(-g0[i],0)
   localF+=local*h*h;localCells+=Number(local>1e-8)
   let gap=g0[i]
   for(let j=0;j<N;j++)gap+=G[i][j]*p[j]
   minGap=Math.min(minGap,gap);minP=Math.min(minP,p[i])
   comp=Math.max(comp,Math.abs(gap*p[i]));roundoff=Math.max(roundoff,Math.abs(gap-g[i]))
   if(gap>1e-10&&p[i]>0)ghost++
   if(p[i]>0){active.push([i,p[i],gap]);loadedGap=Math.max(loadedGap,Math.abs(gap))}
   if(p[i]>1e-8){cells++;if(i<n||i>=N-n||i%n===0||i%n===n-1)edge++}
   F+=p[i]*h*h
  }
  const A=h*h*cells,localA=localCells*h*h
  const feasible=change<tol&&minP>=0&&minGap>=-1e-10&&loadedGap<=1e-10&&comp<=1e-11&&!ghost&&!edge
  return {n,h,delta,sweep,change,diagonal:K[0],minP,minGap,comp,loadedGap,ghost,edge,roundoff,feasible,F0,A0,F,A,dF:F/F0-1,dA:A/A0-1,k,localF,localA,localDF:localF/F0-1,localDA:localA/A0-1,active}
 })
}
const rows=Nset.flatMap(grid)
const solverOK=rows.every(z=>z.feasible&&(z.n!==49||(Math.abs(z.dF)<=.001&&Math.abs(z.dA)<=.019)))
// Transfer via similarity of the paraboloid BEM: lengths in-plane scale by
// sqrt(R*d/delta), gap by d/delta, pressure by E* times gapScale/lengthScale.
// This keeps relative mesh resolution fixed. Load-dependent 30 degree secant
// modulus E*=31000*(1+1.27F)/.75. Solve scalar consistency algebraically.
// Compare FORCE at published-fit depth and AREA at matched applied load.
// 45 degree orientation supplies radius only; no refit. 3D04's 20% gates.
const flat=[]
if(solverOK){
 const reference=JSON.parse(require('fs').readFileSync(__dirname+'/../support3d04/summary.json','utf8')).flat
 for(const z of rows.filter(z=>z.n===49)){
  const fhat=z.F/z.delta**1.5,ahat=z.A/z.delta
  for(const r of reference){
   const R=r.angle===30?.0205:.0145,E=31000/.75,B=1.27
   const c=fhat*E*Math.sqrt(R),h=c*r.x**1.5
   if(B*h>=1)throw Error('secant domain')
   const F=h/(1-B*h),d=(r.N/((1+B*r.N)*c))**(2/3),area=ahat*R*d*1e6
   const dF=F/r.N-1,dA=area/r.fitArea-1
   flat.push({mesh:z.delta,primary:z.delta===.01,angle:r.angle,N:r.N,depthFit_m:r.x,F,dF,depthAtLoad_m:d,area_mm2:area,areaFit_mm2:r.fitArea,dA,priorLocalF:r.pred,priorLocalArea:r.localArea,ok:Math.abs(dF)<=.2&&Math.abs(dA)<=.2})
  }
 }
}
console.log(JSON.stringify({solverOK,rows,flat,flatOK:solverOK&&flat.every(z=>z.ok)}))
