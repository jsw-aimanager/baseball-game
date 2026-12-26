// node compare.mjs
import {readFileSync} from 'node:fs'
const read=p=>JSON.parse(readFileSync(p,'utf8')).rows
function compare(base,boost,moving){
 const err=(a,b)=>Math.max(...a.map((v,j)=>Math.abs(v-b[j])))
 function metrics(r){
  const [[i,j],[k,l]]=r.events
  return {lag_ms:(l-j)*1000,both_ms:1000*(Math.min(j,l)-Math.max(i,k)),free_ms:r.free_ms,speed:r.speed,spin:r.spin,peak:r.peak}
 }
 return base.map((b,i)=>{
  const r=boost[i],d=moving[i]
  if(b.trace.length!==r.trace.length)throw Error("unaligned")
  const residuals=b.trace.map(([t,y,c],j)=>{
   const [T,Y,C]=r.trace[j],w=[.2,-.1]
   return [Math.abs(T-t),err(y.slice(0,12),Y.slice(0,12)),err(y.slice(12,14),w.map((v,k)=>Y[12+k]-v*T)),err(y.slice(14,16),w.map((v,k)=>Y[14+k]-v)),err(y.slice(16,18),Y.slice(16,18)),...C.map((z,k)=>err(c[k].slice(0,6),z.slice(0,6)))]
  })
  const max=residuals[0].map((_,k)=>Math.max(...residuals.map(z=>z[k])))
  if(Math.max(...max,err(b.events.flat(),r.events.flat()))>=1e-8)throw Error("boost")
  return {us:b.us,fixed:metrics(b),moving:metrics(d),maxBoostResiduals:max}
 })
}
console.log(JSON.stringify(compare(read('../chain/case1.json'),read('boost.json'),read('moving.json')),null,2))
