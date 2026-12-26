// Trusted pinned D02 only. No files modified.
import {readFileSync} from 'node:fs'
const extract=html=>{
const D=JSON.parse(html.match(/const D=.*/)[0].slice(8).split(',seams=')[0])
const math=html.split('\n').filter(l=>/^  (const (scale|dot|unit|cross|length)=|function (multiply|rotation|advance|unitQuaternion)\()/.test(l)).join('\n')
const lab=html.slice(html.indexOf('function laboratory'),html.indexOf('function render(L'))
const sim=Function('D',math+'\n'+lab+'\nreturn laboratory(D,{cross,advance})')(D)
return {D,sim}
}
const run=({D,sim})=>{
const {rows,release:r,dt,angularError,linearError,supported}=sim.run()
const {norm,sub,add,mul,cross,dot,unit,I}=sim
const out={dt,supported,angularError,linearError,release_s:r.t,position_m:r.p,v_mps:r.v,unitDirection:unit(r.v),omegaRad_s:r.w,axis:unit(r.w),angularMomentum:mul(r.w,I),fingers:{}}
let total=[0,0,0]
for(const id of [...new Set(rows.flatMap(x=>x.contacts.map(c=>c.id)))]) {
 const pts=D.b.filter(x=>x[0]==id).map(x=>mul(x[3],1000))
 const o=out.fingers[id]={base_mm:pts[0],betweenJoints_mm:pts.slice(1).map((p,i)=>norm(sub(p,pts[i]))),windows_s:[],preloadMeanN_0_50ms:0}
 for(const start of [0,r.t-.008]) {
 let L=[0,0,0],N=0,ft=0,slip=0,maxN=0,ghost=0,frictionL=[0,0,0],active=false
 for(let x of rows){
 if(x.t<start-1e-10||x.t>=r.t)continue
 const c=x.contacts.find(c=>c.id===id)
 if(!c){active=false;continue}
 if(!start){
 if(!active)o.windows_s.push([x.t,x.t+dt]);else o.windows_s.at(-1)[1]=x.t+dt
 if(x.t<.05)o.preloadMeanN_0_50ms+=c.N*dt/.05
 }
 active=true
 const lever=sub(c.ballPoint,x.p)
 L=add(L,mul(cross(lever,c.force),dt));frictionL=add(frictionL,mul(cross(lever,c.ft),dt))
 N+=c.N*dt;ft+=norm(c.ft)*dt;slip+=c.slip*dt
 if(c.gap>0)ghost+=c.N*dt
 maxN=Math.max(maxN,c.N)
 }
 o[start?'last8ms':'all']={L_Nms:L,frictionL,projection_Nms:dot(L,unit(r.w)),normalImpulse_Ns:N,positiveGap_Ns:ghost,absTangent_Ns:ft,relativePath_mm:slip*1000,peakN:maxN}
 if(!start)total=add(total,L)
 }
}
out.sumError=norm(sub(total,out.angularMomentum))
out.groupRatios=[['HS50',30.2/35.1,53.3/69.1],['HS75',32.2/35.1,59/69.1],['PRO75',35.6/39.7,73.1/92.1]]
return out
}
const diagnostic=o=>{
const norm=v=>Math.hypot(...v),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),L=o.angularMomentum,h=L.map(x=>x/norm(L)),A=o.fingers.Index.last8ms,B=o.fingers.Middle.last8ms,d=A.L_Nms.map((x,i)=>x/A.absTangent_Ns-B.L_Nms[i]/B.absTangent_Ns),parallel=dot(d,h)
return {speed:norm(o.v_mps),rpm:norm(o.omegaRad_s)*30/Math.PI,middleGapShare:B.positiveGap_Ns/B.normalImpulse_Ns,axisSensitivity_deg_per_mNs:norm(d.map((x,i)=>x-parallel*h[i]))/norm(L)*.001*180/Math.PI,parallel_mNm_s_per_mNs:parallel,azimuth_deg_per_mNs:o.v_mps[2]/(.145*(o.v_mps[0]**2+o.v_mps[2]**2))*.001*180/Math.PI}
}
const result=run(extract(readFileSync(process.argv[2],"utf8")))
console.log(JSON.stringify({result,diagnostic:diagnostic(result)},null,2))
