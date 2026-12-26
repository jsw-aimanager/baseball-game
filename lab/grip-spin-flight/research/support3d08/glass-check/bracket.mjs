// node bracket.mjs from this folder. No simulation or fit.
import {readFileSync} from 'node:fs'
function inspect(raw){
 const rows=raw.trim().split('\n').map(JSON.parse)
 return rows.map(({n,rows})=>{
  const series=rows.filter(a=>a.angle===30).flatMap(a=>[a.fixed,a.matched]).filter(Boolean).sort((a,b)=>a.d-b.d)
  if(series.some((a,i)=>i&&a.F<series[i-1].F))throw Error('nonmonotone samples')
  const a=series.filter(x=>x.d<1).at(-1),b=series.find(x=>x.d>1)
  if(!a||!b||a.edge||b.edge)throw Error('missing bracket')
  return {n,lower_mm_N:[a.d,a.F],upper_mm_N:[b.d,b.F],LiReported_N:1.87,upper_over_reported:b.F/1.87}
 })
}
console.log(JSON.stringify(inspect(readFileSync('../raw.jsonl','utf8')),null,2))
