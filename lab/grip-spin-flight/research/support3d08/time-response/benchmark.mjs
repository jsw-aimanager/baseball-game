// Run with node benchmark.mjs. No tuning. See protocol.json for graph reading and limitations.
import {readFileSync} from 'node:fs'
const p=JSON.parse(readFileSync(new URL('./protocol.json',import.meta.url),'utf8'))
const compute=p=>{
const {m,b,v,c0,c1,t_ms:t,x_mm:x,F_N:y,dF,dx}=p
const Te=z=>b/m*Math.expm1(m*z)
function trace(u,step=0){
 let mem=0, F=[0]
 for(let i=1;i<t.length;i++){
  let h=(t[i]-t[i-1])/1000,s=(u[i]-u[i-1])/h,a=v+m*s
  mem*=Math.exp(-v*h)
  if(step){
   const n=Math.round(h*1000/step)
   for(let k=0;k<n;k++){
    const q=h*(k+.5)/n
    mem+=h/n*Math.exp(-v*(h-q))*b*s*Math.exp(m*(u[i-1]+s*q))
   }
  }else mem+=b*s*Math.exp(m*u[i-1]-v*h)*(a===0?h:Math.expm1(a*h)/a)
  F.push(c0*Te(u[i])+c1*mem)
 }
 return F
}
const ratio=f=>f[3]/f[1],enn=[(y[3]-dF)/(y[1]+dF),(y[3]+dF)/(y[1]-dF)]
const F=trace(x),elastic=x.map(Te),hold=t.map((z,i)=>i?c0*elastic[1]+(F[1]-c0*elastic[1])*Math.exp(-v*(z-t[1])/1000):0)
const corners=Array.from({length:16},(_,k)=>{
 const u=x.map((z,i)=>i?z+((k>>(i-1))&1?dx:-dx):0)
 const f=trace(u)
 return {x_mm:u,F_N:f,retention:ratio(f)}
})
const checks=[.002,.001].map(step=>({step_ms:step,maxAbsN:Math.max(...trace(x,step).map((f,i)=>Math.abs(F[i]-f)))}))
if(checks[1].maxAbsN>=1e-6||F.some(f=>!Number.isFinite(f)))throw Error('quadrature')
return {t_ms:t,elastic,F,hold,ratios:{figure:ratio(y),visualRange:enn,elastic:ratio(elastic),QLV:ratio(F),constantDepthAfter4ms:ratio(hold),QLVcorners:[Math.min(...corners.map(c=>c.retention)),Math.max(...corners.map(c=>c.retention))]},tau_ms:1000/v,checks,corners,decision:ratio(F)<enn[0]||ratio(F)>enn[1]?'REJECT_MEAN_TRANSFER':'INCONCLUSIVE'}
}
console.log(JSON.stringify(compute(p),null,2))
