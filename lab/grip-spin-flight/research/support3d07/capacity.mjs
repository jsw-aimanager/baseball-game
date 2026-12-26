// Frozen D02 abdf52556b8ec53123002a661a8f7386e8a03664 lab/grip-spin-flight/dynamics/index.html only.
// node capacity.mjs /path/to/trusted/index.html > capacity.json
// Static replay bound, NOT a re-simulation of deformed tissue. Preserve measured-in-simulation
// nonpositive-gap normal loads, moment arms, timing and mu. Give every retained contact
// arbitrary tangent direction within Coulomb disk. Support along u is sum(mu*N*|u cross r|*dt).
// Available >= demand is inconclusive; smaller rules out the original vector under these constraints.
// Windows: last 8ms combined/index/middle, last 5ms combined, after last index until separation.
// Exploratory second axis is normal-load-weighted index lever direction (small index moment capacity).
// Stepwise deficits prohibit borrowing capacity from another instant. No player, spin or aim validation.
import {readFileSync} from 'node:fs'
const extract=html=>{
const D=JSON.parse(html.match(/const D=.*/)[0].slice(8).split(',seams=')[0])
const math=html.split('\n').filter(l=>/^  (const (scale|dot|unit|cross|length)=|function (multiply|rotation|advance|unitQuaternion)\()/.test(l)).join('\n')
const lab=html.slice(html.indexOf('function laboratory'),html.indexOf('function render(L'))
const sim=Function('D',math+'\n'+lab+'\nreturn laboratory(D,{cross,advance})')(D)
return {D,sim}
}
const bound=(sim,dt)=>{
 const {rows,release:r,o}=sim.run({},dt)
 const {I,dot,add,sub,mul,norm,unit,cross}=sim
 const end=rows.indexOf(r),lastIndex=rows.findLastIndex(x=>x.contacts.some(c=>c.id==='Index'))
 const start=end-Math.round(.008/dt), trace=[]
 for(let x of rows.slice(start,end))for(let c of x.contacts)trace.push([x.t,c.id,c.gap,c.N,sub(c.ballPoint,x.p),c.ft,c.tau])
 function window(i,id){
 const all=trace.filter(([t,k])=>t>=rows[i].t&&(!id||k===id))
 const sum=a=>a.reduce((s,c)=>add(s,mul(c[6],dt)),[0,0,0])
 const target=sum(all),axis=unit(target),geom=all.filter(c=>c[2]<=0)
 const cap=a=>a.reduce((s,c)=>s+dt*o.mu*c[3]*norm(cross(axis,c[4])),0)
 const fullCap=cap(all),available=cap(geom)
 const closure=id?null:norm(sub(target,mul(sub(r.w,rows[i].w),I)))
 if(closure>1e-12||norm(target)>fullCap+1e-12)throw Error('balance')
 return {start:rows[i].t,end:r.t,id,steps:end-i,contacts:all.length,surface:geom.length,deltaL:target,required:norm(target),fullCap,available,shortfall:Math.max(0,norm(target)-available),retainedVector:sum(geom),closure,finalAxisGapContribution:dot(unit(r.w),sub(target,sum(geom)))}
 }
 return {dt,mu:o.mu,I,traceColumns:['s','finger','gap_m','N','r_m','Ft_N','tau_Nm'],trace,windows:[window(start,null),window(start,'Index'),window(start,'Middle'),window(end-Math.round(.005/dt),null),window(lastIndex+1,null)]}
}
const check=a=>{
let sum=0,pos=0,tot=0,torqueErr=0,excess=0,proj=0,forceMax=0
const norm=v=>Math.hypot(...v),target=a.windows[0].deltaL,u=target.map(x=>x/norm(target)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>a.map((_,i)=>a[(i+1)%3]*b[(i+2)%3]-a[(i+2)%3]*b[(i+1)%3])
const times=new Map()
for(let [t,id,g,N,r,f,tau] of a.trace){
 let row=times.get(t)||[0,0]
 row[0]+=dot(u,tau)
 if(g<=0)row[1]+=a.mu*N*norm(cross(u,r))
 else {pos+=N*a.dt;proj+=dot(u,tau)*a.dt;forceMax=Math.max(forceMax,N)}
 if(id==='Middle')tot+=N*a.dt
 torqueErr=Math.max(torqueErr,norm(cross(r,f).map((x,k)=>x-tau[k])))
 excess=Math.max(excess,norm(f)-a.mu*N)
 times.set(t,row)
}
for(let [wanted,cap] of times.values())sum+=Math.max(0,wanted-cap)*a.dt
return {middlePositiveGapNShare:pos/tot,peakPositiveGap_N:forceMax,positiveGapProjectedL:proj,stepwiseDeficit_Nms:sum,stepwiseDeficitFraction:sum/norm(target),torqueErr,excess,capFractions:a.windows.map(w=>w.available/w.required)}
}
const axis=a=>{
const n=Math.hypot,abs=v=>n(...v),dot=(x,y)=>x.reduce((s,j,i)=>s+j*y[i],0),sum=(x,y)=>x.map((v,i)=>v+y[i]),cross=(x,y)=>x.map((_,i)=>x[(i+1)%3]*y[(i+2)%3]-x[(i+2)%3]*y[(i+1)%3])
let b=a.trace.filter(x=>x[1]==='Index').map(x=>x[4].map(v=>v*x[3])).reduce(sum),u=b.map(x=>x/abs(b))
let demand=Math.abs(dot(u,a.windows[0].deltaL)),max=a.trace.reduce((s,x)=>s+(x[2]<=0?a.mu*x[3]*abs(cross(u,x[4]))*a.dt:0),0)
return {u,demand,max,ratio:max/demand}
}
const {sim}=extract(readFileSync(process.argv[2],"utf8"))
console.log(JSON.stringify([.000125,.0000625].map(dt=>{const a=bound(sim,dt);return {...a,checks:check(a),indexAxis:axis(a)}})))
