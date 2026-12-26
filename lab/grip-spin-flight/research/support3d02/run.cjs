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
const adjusted=source.replace('let r=rot(X,rad*angle);',"if(n==='Ring'&&o.ik)angle=o.ik[j];let r=rot(X,rad*angle);if(n==='Ring'&&j===1&&o.ik)r=Q(rot(Z,o.ik[4]*rad),r);")
const {D,L}=Function('const window={};'+adjusted+';return {D,L:laboratory(D,window.BallPhysics)}')()
const {add,sub,mul,cross,dot,norm,unit,rot,turn,R,m,I}=L
// Geometry-only solve, one selection before dynamics. Static only.
// PMC11436331, healthy active ring MCP flexion mean 84.2 +/- 8.6 deg.
// Proxy D02 local rotations, NOT measured anatomical angles. Conservative
// search caps 70/85/55 deg, MCP side sweep <=18 deg toward middle.
// Angular coupling band is a design prior. Individual joint axes unknown.
// Keep D02's ball, all bones, three loaded digit poses and their initial gaps.
// No preload added. Root solve on the OUTSIDE. No dynamic objective.
const deg=Math.PI/180,home=L.hand(0,L.defaults),faces=D.f
const pose=(x,y,z,a)=>L.hand(0,{...L.defaults,ik:[0,x,y,z,a]})
const nearest=h=>L.nearest(home.center,h)
const initial=nearest(home)
const weight=(hit,bone)=>hit.ids.reduce((s,i,k)=>s+hit.weights[k]*D.v[i][1].reduce((v,[b,w])=>v+(b===bone?w:0),0),0)
const ringFaces=faces.filter(f=>f[3]==='Ring')
const gap=h=>nearest(h).Ring.gap
// Screen added ring-to-hand surface crossings (noncoplanar, nonadjacent).
function collisions(h){
 const tris=faces.map(f=>{
 const t=f.slice(0,3).map(i=>h.verts[i])
 return {f,t,lo:[0,1,2].map(k=>Math.min(...t.map(v=>v[k]))),hi:[0,1,2].map(k=>Math.max(...t.map(v=>v[k])))} })
 function crossTri(u,t){
 const [a,b,c]=t,e=sub(b,a),f=sub(c,a),n=cross(e,f)
 for(let k=0;k<3;k++){
  const d=sub(u[(k+1)%3],u[k]),den=dot(d,n)
  if(Math.abs(den)<1e-16)continue
  const r=sub(u[k],a),x=-dot(r,n)/den
  if(x<=1e-8||x>=1-1e-8)continue
  const v=add(r,mul(d,x)),i=dot(cross(v,f),n)/dot(n,n),j=dot(cross(e,v),n)/dot(n,n)
  if(i>=0&&j>=0&&i+j<=1)return true
 }
 return false
 }
 let bad=[]
 for(let i=0;i<tris.length;i++){
 const a=tris[i];if(a.f[3]!=='Ring')continue
 for(let j=0;j<tris.length;j++){
 const b=tris[j];if(b.f[3]==='Ring'&&j<=i)continue
 if(a.lo[0]>b.hi[0]||a.hi[0]<b.lo[0]||a.lo[1]>b.hi[1]||a.hi[1]<b.lo[1]||a.lo[2]>b.hi[2]||a.hi[2]<b.lo[2])continue
 if(a.f.slice(0,3).some(k=>b.f.includes(k)))continue
 if(crossTri(a.t,b.t)||crossTri(b.t,a.t))bad.push(i+':'+j)
 }}
 return bad
}
const prior=collisions(home),shortlist=[],rejects=[]
D.f=ringFaces
for(let m=10;m<=70;m+=5)for(let p=10;p<=85;p+=5)for(const ratio of [.5,.7]){
 const d=p*ratio
 if(d>55)continue
 let outer=0,inner=-18
 if(gap(pose(m,p,d,outer))<0||gap(pose(m,p,d,inner))>0)continue
 for(let j=0;j<18;j++){
 const mid=(outer+inner)/2
 if(gap(pose(m,p,d,mid))<0)inner=mid;else outer=mid
 }
 const h=pose(m,p,d,outer),c=nearest(h).Ring,w=weight(c,12)
 if(w<.5||c.gap<0||c.gap>1e-6)continue
 // Penalize large joint excursion and avoid marginal distal association.
 const loss=((m-5.64)/70)**2+((p-12)/85)**2+((d-8.76)/55)**2+(outer/18)**2+2*(1-w)
 shortlist.push({angles:[m,p,d,outer],loss,distal:w,gap:c.gap})
}
D.f=faces
shortlist.sort((a,b)=>a.loss-b.loss)
let chosen=null
for(const z of shortlist){
 const h=pose(...z.angles),c=nearest(h)
 if(Object.keys(initial).some(id=>id!=='Ring'&&(['Index','Middle','Thumb'].includes(id)?Math.abs(c[id].gap-initial[id].gap)>1e-8:c[id].gap<0))){rejects.push('gap');continue}
 const added=collisions(h).filter(pair=>!prior.includes(pair))
 if(added.length){rejects.push(added.length);continue}
 chosen=z;break
}
const geometry={chosen,shortlist,prior,rejects,initialGap:initial.Ring.gap}

if(!chosen){console.log(JSON.stringify({geometry,results:[]}))}else{
const H=pose(...chosen.angles),O=[0,0,0],names=['Thumb','Index','Middle','Ring'],base=[13,1,4,10]
const J=.0002220938917931667,K=17.805803393762506,C=2*Math.sqrt(K*J)
const pivot=base.map(i=>add(H.wrist,turn(H.q,D.b[i][3])))
const axis=base.map((i,a)=>turn(H.q,a?turn(rot([0,0,1],a===1?.11:a===2?-.03:chosen.angles[3]*deg),[1,0,0]):[0,0,1]))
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
console.log(JSON.stringify({geometry,range,J,K,C,base,names,pivot,axis,results}))

}