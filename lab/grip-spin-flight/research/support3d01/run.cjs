// node run.cjs > results.json. D02 abdf52556b8ec53123002a661a8f7386e8a03664
// Independent 3D static-grip gate: D02 hand fixed through 50 ms, before wrist drive.
// SI. No virtual skin, retargeting, release, timed opening, learned policy or tendons.
// Base X flexion on Index/Middle/Ring; Thumb base local Z opposition.
// Delta from bind-adjusted D02, NOT absolute human ROM. Synthetic rotor J and K
// from previous thumb trial, servo bounded at 1 Nm. Stop crossings fail.
// Full hand: D02 support (<2mm drift, final speed <.05 m/s, >=2 loaded throughout)
// AND all four load together in last 10ms with >=50% distal bone weight.
// Reject on any positive-gap load, friction excess >1e-10 N, >2mm penetration,
// stop hit or impulse residual >1e-10 SI. Both dt must pass. Otherwise stop
// before pitching; no inference of release timing. Controls remove labelled
// contact forces only (geometry and cross-skinning unchanged).
const html=require('fs').readFileSync(__dirname+'/../../dynamics/index.html','utf8')
const source=html.split(/<script[^>]*>/).slice(1).map(x=>x.split('</script>')[0]).join('\n').split('function render(')[0]
 .replace('return {verts,elbow,wrist,q,center:add(wrist,turn(q,fit.after.center))};\n}\nfunction bary','return {verts,B,elbow,wrist,q,center:add(wrist,turn(q,fit.after.center))};\n}\nfunction bary')
 .replace('broad=R+.012','broad=R+.045')
 .replace('{gap,pt,n:unit(d),sample}','{gap,pt,n:unit(d),sample,ids:[i,j,k],weights:[u,v,w]}')
const {D,L}=Function('const window={};'+source+';return {D,L:laboratory(D,window.BallPhysics)}')()
const {add,sub,mul,cross,dot,norm,unit,rot,turn,R,m,I}=L
const H=L.hand(0,L.defaults),O=[0,0,0],names=['Thumb','Index','Middle','Ring'],base=[13,1,4,10]
const J=.0002220938917931667,K=17.805803393762506,C=2*Math.sqrt(K*J)
const pivot=base.map(i=>add(H.wrist,turn(H.q,D.b[i][3])))
const axis=base.map((i,a)=>turn(H.q,a?turn(rot([0,0,1],a===1?.11:a===2?-.03:0),[1,0,0]):[0,0,1]))
// LBS: rotate each affected bone contribution around its own base, then
// blend; derivative per radian includes barycentric and skin weights.
const parts=D.v.map(([v,W])=>W.map(([i,w])=>{
 const a=names.indexOf(D.b[i][0]),P=add(turn(H.B[i][0],v),H.B[i][1])
 return {i,w,a,d:a<0?O:sub(P,pivot[a])}
}))
const range={wide:[-.16,.34],tight:[-.065,.28]}
function test(profile,remove,dt){
 const [lo,hi]=range[profile],q=base.map(()=>0),u=q.slice(),net=q.slice(),peakQ=q.slice(),p0=H.center
 let p=p0,v=O,w=O,lin=O,ang=O,drift=0,over=0,ghost=0,cap=0,stop=0,minCount=9,distal=true,err=0,pair=0
 const fingers=Object.fromEntries(names.map(id=>[id,{events:[],impulse:0,peakN:0,peakFt:0,minGap:Infinity,slip_m:0,spinSurface_m:0,peakDistal:0}]))
 const frames=[],end=Math.round(.05/dt)
 for(let step=0;step<=end;step++){
  const t=step*dt,Q=axis.map((a,k)=>rot(a,q[k])),tau=base.map(()=>0)
  const verts=parts.map((row,i)=>{
    let x=H.verts[i];for(const r of row)if(r.a>=0){r.arm=turn(Q[r.a],r.d);x=add(x,mul(sub(r.arm,r.d),r.w))}
    return x
  })
  const nearest=L.nearest(p,{verts}),snap={}
  let F=[0,-9.80665*m,0],M=O,count=0,event=false
  for(const [id,c] of Object.entries(nearest)){
   const {pt,n,gap,ids,weights}=c,a=names.indexOf(id),jac=base.map(()=>O)
   let distalWeight=0
   ids.forEach((i,k)=>{for(const z of parts[i])if(z.a>=0){
    const j=z.a,h=weights[k]*z.w
    if(j===a&&z.i===base[j]+2)distalWeight+=h
    jac[j]=add(jac[j],mul(cross(axis[j],z.arm),h))
   }})
   const skin=jac.reduce((s,d,j)=>add(s,mul(d,u[j])),O),arm=sub(pt,p),spin=cross(w,arm)
   const rel=sub(add(v,spin),skin),vn=dot(n,rel),vt=sub(rel,mul(n,vn))
   const N=gap<0&&remove!==id?Math.max(0,-15500*gap-28*vn):0
   const ft=mul(unit(vt),-Math.min(.65*N,65*norm(vt))),force=add(mul(n,N),ft),reaction=mul(force,-1)
   const moment=cross(arm,force)
   over=Math.max(over,-gap);cap=Math.max(cap,norm(ft)-.65*N)
   if(gap>0&&norm(force)>0)ghost++
   if(N>0){
    count++;F=add(F,force);M=add(M,moment)
    for(let j=0;j<4;j++)tau[j]+=dot(jac[j],reaction)
    pair=Math.max(pair,norm(add(force,reaction)),norm(add(add(cross(p,force),moment),cross(pt,reaction))))
   }
   const z=fingers[id]
   if(z){
    if((z.events.length%2===1)!==(N>0)){z.events.push(t);event=true}
    z.minGap=Math.min(gap,z.minGap);z.peakN=Math.max(N,z.peakN);z.peakFt=Math.max(norm(ft),z.peakFt)
    if(N>0&&step<end){z.impulse+=N*dt;z.slip_m+=norm(vt)*dt;z.spinSurface_m+=norm(spin)*dt;z.peakDistal=Math.max(z.peakDistal,distalWeight)}
   }
   snap[id]={gap,N,Ft:norm(ft),slipSpeed:norm(vt),spinSpeed:norm(spin),distalWeight,ids,weights,pt,force}
  }
  if(t>=.04&&!names.every(k=>snap[k]?.N>0&&snap[k].distalWeight>=.5))distal=false
  minCount=Math.min(minCount,count);drift=Math.max(drift,norm(sub(p,p0)))
  if(event||step%Math.round(.001/dt)===0)frames.push({t,p,v,w,q:q.slice(),u:u.slice(),tau,snap})
  if(step===end)break
  for(let j=0;j<4;j++){
   const x=q[j]-Math.max(lo,Math.min(hi,q[j]))
   const T=tau[j]+Math.max(-1,Math.min(1,-K*q[j]-C*u[j]))-80*x-(x ? .12*u[j] : 0)
   net[j]+=dt*T;u[j]+=dt*T/J;q[j]+=dt*u[j]
   peakQ[j]=Math.max(peakQ[j],Math.abs(q[j]));err=Math.max(err,Math.abs(J*u[j]-net[j]))
   stop=Math.max(stop,q[j]-hi,lo-q[j])
  }
  lin=add(lin,mul(F,dt));ang=add(ang,mul(M,dt))
  p=add(p,mul(add(v,mul(F,.5*dt/m)),dt));v=add(v,mul(F,dt/m));w=add(w,mul(M,dt/I))
 }
 const speed=norm(v),supported=drift<.002&&speed<.05&&minCount>=2
 const linear=norm(sub(mul(v,m),lin)),angular=norm(sub(mul(w,I),ang))
 const numerical=!ghost&&cap<=1e-10&&Math.max(err,pair,linear,angular)<=1e-10
 return {profile,remove,dt,supported,distal,numerical,gate:!remove&&supported&&distal&&numerical&&!stop&&over<=.002,
 drift,speed,minCount,over,ghost,cap,stop,peakQ,err,pair,linear,angular,fingers,frames}
}
const results=[]
for(const profile of Object.keys(range))for(const dt of [.000125,.0000625])for(const remove of [null,'Thumb','Ring'])results.push(test(profile,remove,dt))
console.log(JSON.stringify({range,J,K,C,base,names,pivot,axis,results}))
