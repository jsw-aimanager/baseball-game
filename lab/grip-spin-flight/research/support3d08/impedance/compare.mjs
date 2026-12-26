// node compare.mjs from this directory
import {readFileSync} from "node:fs"
const read=f=>JSON.parse(readFileSync(f,"utf8"))
function report(a,b){
 function detail(o,gain){
  return o.rows.map(({events,trace,checks,peak,J,free_ms})=>{
   const [x,y]=events,closed=x.length===2&&y.length===2
   const history=trace.map(([t,state,c])=>{
    const u=Math.min(1,Math.max(0,(t-.02)/.11)),q=1-u**3*(10+u*(-15+6*u)),v=-30*u*u*(1-u)**2/.11
    return [t,...[[20,35,20],[25,30,25]].map((init,i)=>{
     const pos=state.slice(i*6,i*6+3),vel=state.slice(i*6+3,i*6+6)
     const motors=init.map((z,j)=>{
      const h=j?gain:1,r=z*Math.PI/180,cap=[.06,.03,.02][j]
      return Math.min(cap,Math.max(-cap,h*[.08,.035,.015][j]*(r*q-pos[j])+Math.sqrt(h)*[.003,.0008,.00018][j]*(r*v-vel[j])))
     })
     return {normal:c[i][3],tangent:c[i][4],deg:pos.map(k=>k*180/Math.PI),rad_s:vel,motor_Nm:motors,contact_Nm:c[i].slice(9)}
    })]
   })
   return {events,lag_ms:closed?(y[1]-x[1])*1000:null,overlap_ms:closed?(Math.min(y[1],x[1])-Math.max(y[0],x[0]))*1000:null,peak,J,free_ms:closed?free_ms:0,checks,history}
  })
 }
 return {control:detail(a,1),candidate:detail(b,1.5)}
}
console.log(JSON.stringify(report(read("../chain/case1.json"),read("case1.json"))))