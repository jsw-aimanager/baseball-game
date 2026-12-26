// Independent falsification 04. Pinned baseline b9b9009585c3f76f736ea82dd648576f74d16255.
// Hold fixed posture, quadrature, reference ball, damping and friction.
// Each arm modifies only index/middle distal geometry and/or local elasticity.
// Same simultaneous four-digit criteria plus flat gate. Wide and tight EOM
// identical inside tight limits. Verify trajectory containment before reuse;
// otherwise integrate tight separately. No retuning or control knockouts.
// Static low-load diagnostic, SI. PMC5332579 Tables 1/2. Compare published
// aggregate fits, not individual raw data. Pooled secant parameters for force,
// 2mm/s area power fits for area. 45 degrees held out; no fitting to area.
// Reuse pad-normal Hertz secant. Paraboloid surface approach x-r²/(2R).
// To transfer to LOCAL quadrature p(z)=F30'(z)/(2*pi*R30). Therefore the
// predicted force on flat at radius R is R/R30*F30(x), projected area
// 2*pi*R*x. Unlike Hertz, local columns cannot lift skin outside a patch.
// Pressure capped at 2N equivalent compression for diagnostic use only.
const pi=Math.PI,refR=.0205,B=1.27,coef=(r,E)=>4*Math.sqrt(r)*E/(3*.75)
const c0=coef(refR,31000),depth=(f,c,b)=>(f/((1+b*f)*c))**(2/3)
const maxD=depth(2,c0,B)
function pressure(d){
 const z=Math.min(d,maxD),h=Math.sqrt(z)
 return 1.5*c0*h/(2*pi*refR*(1-B*c0*z*h)**2)
}
function flatForce(r,d){
 let f=0;for(let i=0;i<4096;i++)f+=pressure((i+.5)*d/4096)
 return f*2*pi*r*d/4096
}
const flat=[]
for(const [angle,r,E,b,k,power] of [[30,refR,31000,B,91.9,.37],[45,.0145,36000,1.72,70.9,.36]]){
 for(const N of [.02,.1,.25,.5,1,2]){
  const x=depth(N,coef(r,E),b),pred=flatForce(r,x),fitArea=k*N**power
  const need=depth(N*refR/r,c0,B)
  const localArea=need>maxD?null:2*pi*r*need*1e6
  flat.push({angle,N,x,pred,fitArea,localArea,legacyHertzArea:pi*r*need*1e6,
    old03N:pi*r*x*x*15500/43.355e-6,old03Area:2*pi*r*Math.sqrt(N*43.355e-6/(pi*r*15500))*1e6})
 }
}
const flatOK=flat.every(row=>Math.abs(row.pred/row.N-1)<=.2&&row.localArea!==null&&Math.abs(row.localArea/row.fitArea-1)<=.2)
// Screening tolerance is synthetic. Continue failed holdout as mechanism
// counterexample only. No refitting. No transfer if flatOK false.
const source03=JSON.parse(require('fs').readFileSync(__dirname+'/../support3d03/summary.json','utf8'))
const variants=[]
for(const variant of ['geometry','law','both']){
 const changeShape=variant!=='law',changeLaw=variant!=='geometry',edits=[]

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
 .replace('broad=R+.012','broad=R+.002')
 .replace('{gap,pt,n:unit(d),sample}','{gap,pt,n:unit(d),sample,ids:[i,j,k],weights:[u,v,w]}')
const adjusted=source.replace('if(!out[n]||out[n].gap>gap)','if(gap<0)H.hits.push([i,j,k,n]);if(!out[n]||out[n].gap>gap)').replace('let r=rot(X,rad*angle);',"if(n==='Ring'&&o.ik)angle=o.ik[j];let r=rot(X,rad*angle);if(n==='Ring'&&j===1&&o.ik)r=Q(rot(Z,o.ik[4]*rad),r);")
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
const chosen={"angles":[15,35,17.5,-7.8331146240234375],"loss":0.5153251725593493,"distal":0.8952,"gap":2.5158647935785705e-8},geometry={chosen}
if(!chosen){console.log(JSON.stringify({geometry,results:[]}))}else{
const H=pose(...chosen.angles),O=[0,0,0],names=['Thumb','Index','Middle','Ring'],base=[13,1,4,10]
const J=.0002220938917931667,K=17.805803393762506,C=2*Math.sqrt(K*J)
const pivot=base.map(i=>add(H.wrist,turn(H.q,D.b[i][3])))
const axis=base.map((i,a)=>turn(H.q,a?turn(rot([0,0,1],a===1?.11:a===2?-.03:chosen.angles[3]*deg),[1,0,0]):[0,0,1]))
// LBS: rotate each affected bone contribution around its own base, then
// blend; derivative per radian includes barycentric and skin weights.
// Initial spherical cap oriented by the original closest surface tangent.
// Localized to one equivalent 1N patch radius. Smooth taper. Explicit vertex
// displacements co-rotate with the original bone contributions. Not a gap bias.
const offset=H.verts.map(()=>O)
if(changeShape){
 const initial=L.nearest(H.center,{verts:H.verts,hits:[]})
 for(const a of [1,2]){
  const c=initial[names[a]],rad=Math.sqrt(91.9e-6/pi)
  for(let i=0;i<D.v.length;i++){
   const w=D.v[i][1].find(x=>x[0]===base[a]+2)?.[1]||0
   if(!w)continue
   const diff=sub(H.verts[i],c.pt),z=dot(diff,c.n),r2=Math.max(0,dot(diff,diff)-z*z)
   if(r2>=rad*rad||Math.abs(z)>rad)continue
   const change=w*(1-r2/(rad*rad))**2*(Math.sqrt(refR*refR-r2)-refR-z)
   offset[i]=mul(c.n,change)
   edits.push({digit:names[a],vertex:i,delta:offset[i]})
  }
 }
 H.verts=H.verts.map((x,i)=>add(x,offset[i]))
}
const parts=D.v.map(([v,W],vertex)=>W.map(([i,w])=>{
 const a=names.indexOf(D.b[i][0]),P=add(add(turn(H.B[i][0],v),H.B[i][1]),offset[vertex])
 return {i,w,a,d:a<0?O:sub(P,pivot[a])}
}))
const range={wide:[-.16,.34],tight:[-.065,.28]}
// Frozen support3d02 poses, no temporal interpolation. n*n equal area
// barycentric centroids per triangle. Integrate local pressure using CURRENT area.
// Effective stiffness/damping per m^2 = support02 constants / synthetic 43.355 mm²
// (prior pad-normal peak patch, NOT measured). No dependence on point count.
// n=16 settle; 8,16,32,64 same pose convergence. Additional gates: at 16 and 32
// total N within 5% of 64 for each pose; loaded index CoP jump < 22.74mm both
// on fixed 5/6ms and all adjacent loaded 1ms settle frames. No filtering.
// Distal criterion applied to pressure weighted mean of bone weights per digit.
// Flag any per-digit peak above prior 4.959 N; this is NOT a human safety limit.
const frozen=[{"t":0,"p":[0.01,1.5486522801779916,-0.3051896079548005],"q":[0,0,0,0],"u":[0,0,0,0],"v":[0,0,0],"w":[0,0,0],"old":[0.024888509946425337,1.5477236894464736,-0.33851151815520863]},{"t":0.005,"p":[0.009972438952491608,1.5486014807874888,-0.30532807367638176],"q":[0.000029561882288289852,-0.0021762146020245223,0,-0.0009404133337278674],"u":[-0.024194618454481096,-0.551144220248571,0,-0.31853648479621566],"v":[-0.0035810654376907027,-0.013250305124800134,-0.03090809425552543],"w":[-0.21490786920290977,0.07118552311615355,-0.17251357486926522],"old":[0.024880256937331268,1.5476043393783008,-0.3386273251422147]},{"t":0.006,"p":[0.009970310264621555,1.5485892040587572,-0.30535680450735453],"q":[-0.0000026688888498176046,-0.0026837387254916643,0,-0.0012431524316969568],"u":[-0.039552274136569324,-0.4489374232192441,0,-0.2887489527996967],"v":[-0.00026459523195145615,-0.010209185812778698,-0.026440401921085453],"w":[-0.2415897554232812,0.037489972194238406,-0.13388790790663804],"old":[0.02234663240402684,1.5261962457611884,-0.33137709317548675]},{"t":0.05,"p":[0.010004819292868542,1.5485483256338175,-0.3053928195753576],"q":[-0.0001708306823219399,-0.003922724631725775,-0.0002034578754542399,-0.0011510867944665023],"u":[0.003819040277992612,-0.004812886864242482,0.001490382593850301,0.0033049895588053058],"v":[0.0001729597273430181,-0.0003993544265686627,-0.00000472062173647958],"w":[0.0032873594006323148,0.0006897345119916352,-0.008361854924042239],"old":[0.022344201785420834,1.5261690974017814,-0.33141758458406884]}]
const areaRef=43.355e-6
const grids={}
for(const n of [8,16,32,64]){
 let grid=[]
 for(let i=0;i<n;i++)for(let j=0;i+j<n;j++){
  grid.push([(i+1/3)/n,(j+1/3)/n])
  if(i+j<n-1)grid.push([(i+2/3)/n,(j+2/3)/n])
 }
 if(grid.length!==n*n)throw Error('area')
 grids[n]=grid
}
function manifold({p,v,w,q,u},n,remove){
 const Q=axis.map((a,k)=>rot(a,q[k])),tau=base.map(()=>0)
 const verts=parts.map((row,i)=>{
  let x=H.verts[i];for(const r of row)if(r.a>=0){r.arm=turn(Q[r.a],r.d);x=add(x,mul(sub(r.arm,r.d),r.w))}
  return x
 })
 let capped=0,F=O,M=O,pair=0,cap=0,ghost=0,over=0,net=0,pts=0,fn=O,tn=O,high=0
 const snap={},vs=[],grid=grids[n],hits=[]
 // Exact closest face distance for overlap only, not a quadrature weight.
 const near=L.nearest(p,{verts,hits})
 for(const [id,c] of Object.entries(near)){
   over=Math.max(over,-c.gap)
   snap[id]={gap:c.gap,N:0,Ft:0,slipSpeed:0,spinSpeed:0,distalWeight:0,pt:null,force:O,area:0,points:0}
 }
 function info(i){
   if(vs[i])return vs[i]
   let vel=O,weights=[0,0,0,0]
   for(let z of parts[i])if(z.a>=0){
    z.jac=mul(cross(axis[z.a],z.arm),z.w)
    vel=add(vel,mul(z.jac,u[z.a]))
    if(z.i===base[z.a]+2)weights[z.a]+=z.w
   }
   return vs[i]={vel,weights}
 }
 for(const [i,j,k,id] of hits){
  if(remove===id)continue
  const s=snap[id],a=names.indexOf(id),A=verts[i],B=verts[j],C=verts[k],b=sub(B,A),c=sub(C,A)
  const area=norm(cross(b,c))/(2*n*n),scale=area/areaRef
  const x=info(i),y=info(j),z=info(k)
  for(let l=0;l<grid.length;l++){
   const h=grid[l][0],g=grid[l][1],d=1-h-g
   const rx=A[0]-p[0]+h*b[0]+g*c[0],ry=A[1]-p[1]+h*b[1]+g*c[1],rz=A[2]-p[2]+h*b[2]+g*c[2]
   const rr=rx*rx+ry*ry+rz*rz
   if(rr>=R*R)continue
   const dist=Math.sqrt(rr),arm=[rx,ry,rz],normal=mul(arm,-1/dist),pt=add(arm,p),spin=cross(w,arm)
   const skin=add(mul(x.vel,d),add(mul(y.vel,h),mul(z.vel,g)))
   const rel=sub(add(v,spin),skin),vn=dot(normal,rel),vt=sub(rel,mul(normal,vn)),sl=norm(vt)
   const wt=(a===1||a===2)?x.weights[a]*d+y.weights[a]*h+z.weights[a]*g:0
   const z0=R-dist
   if(changeLaw&&wt>0&&z0>maxD)capped++
   const elastic=changeLaw&&wt>0?(1-wt)*15500*z0+wt*areaRef*pressure(z0):15500*z0
   const N=Math.max(0,scale*(elastic-28*vn))
   if(!N)continue
   const ft=mul(unit(vt),-Math.min(.65*N,65*sl*scale)),force=add(mul(normal,N),ft),reaction=mul(force,-1)
   const moment=cross(arm,force)
   cap=Math.max(cap,norm(ft)-.65*N)
   if(dist>R)ghost++
   F=add(F,force);M=add(M,moment);net+=N;pts++
   fn=add(fn,reaction);tn=add(tn,cross(pt,reaction))
   function project(vertex,t){for(const z of parts[vertex])if(z.a>=0)tau[z.a]+=t*dot(z.jac,reaction)}
   project(i,d);project(j,h);project(k,g)
   s.N+=N;s.Ft+=norm(ft);s.area+=area;s.points++;s.force=add(s.force,force)
   s.pt=add(s.pt||O,mul(pt,N));s.slipSpeed+=N*sl;s.spinSpeed+=N*norm(spin)
   if(a>=0)s.distalWeight+=N*(x.weights[a]*d+y.weights[a]*h+z.weights[a]*g)
   high=Math.max(high,N/area)
  }
 }
 for(const z of Object.values(snap))if(z.N>0){
  z.pt=mul(z.pt,1/z.N);z.distalWeight/=z.N;z.slipSpeed/=z.N;z.spinSpeed/=z.N
 }
 pair=Math.max(norm(add(F,fn)),norm(add(add(cross(p,F),M),tn)))
 return {capped,F,M,net,pts,high,pair,cap,ghost,over,snap,tau}
}
const convergence=frozen.map(f=>({t:f.t,old:f.old,levels:[8,16,32,64].map(n=>({n,...manifold(f,n,null)}))}))

function test(profile,remove,dt){
 const [lo,hi]=range[profile],q=base.map(()=>0),u=q.slice(),net=q.slice(),peakQ=q.slice(),p0=H.center
 let capped=0;let p=p0,v=O,w=O,lin=O,ang=O,drift=0,over=0,ghost=0,cap=0,stop=0,minCount=9,distal=true,err=0,pair=0
 const fingers=Object.fromEntries(names.map(id=>[id,{events:[],distalNs:0,remainingNs:0,impulse:0,peakN:0,peakFt:0,minGap:Infinity,slip_m:0,spinSurface_m:0,peakDistal:0}]))
 const frames=[],end=Math.round(.05/dt)
 for(let step=0;step<=end;step++){
  const t=step*dt,res=manifold({p,q,u,v,w},16,remove),{snap,tau,M}=res
  const F=add(res.F,[0,-9.80665*m,0])
  let count=0,event=false
  capped+=res.capped;pair=Math.max(pair,res.pair);cap=Math.max(cap,res.cap);over=Math.max(over,res.over);ghost+=res.ghost
  for(const [id,c] of Object.entries(snap)){
   const {N,gap,Ft,slipSpeed,spinSpeed,distalWeight}=c
   if(N>0)count++
   const z=fingers[id]
   if(z){
    if((z.events.length%2===1)!==(N>0)){z.events.push(t);event=true}
    z.minGap=Math.min(gap,z.minGap);z.peakN=Math.max(N,z.peakN);z.peakFt=Math.max(Ft,z.peakFt)
    if(N>0&&step<end){z.impulse+=N*dt;z.distalNs+=N*dt*distalWeight;z.remainingNs+=N*dt*(1-distalWeight);z.slip_m+=slipSpeed*dt;z.spinSurface_m+=spinSpeed*dt;z.peakDistal=Math.max(z.peakDistal,distalWeight)}
   }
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
 return {capped,profile,remove,dt,supported,distal,numerical,gate:!remove&&supported&&distal&&numerical&&!stop&&over<=.002,
 drift,speed,minCount,over,ghost,cap,stop,peakQ,err,pair,linear,angular,fingers,frames}
}
const results=[]
for(const dt of [.000125,.0000625]){
 const t=test('wide',null,dt);results.push(t)
 if(Math.max(...t.peakQ)<.065)t.alsoTight=true
 else results.push(test('tight',null,dt))
}
const convergenceOK=convergence.every(x=>x.levels.slice(1,3).every(z=>Math.abs(z.net/x.levels[3].net-1)<=.05))
const jump=convergence[1].levels.map((z,k)=>z.snap.Index.pt&&convergence[2].levels[k].snap.Index.pt?norm(sub(z.snap.Index.pt,convergence[2].levels[k].snap.Index.pt)):null)
for(const r of results){
 let pts=r.frames.filter(f=>Math.abs(f.t*1000-Math.round(f.t*1000))<1e-7).map(f=>f.snap.Index?.pt)
 let jumps=pts.slice(1).map((p,i)=>p&&pts[i]?norm(sub(p,pts[i])):null)
 r.jumps=jumps;r.peakFlag=Object.values(r.fingers).some(x=>x.peakN>4.959)
 r.accept=r.gate&&convergenceOK&&jump[1]!=null&&jump[1]<.02274&&jumps.every(x=>x!=null&&x<.02274)&&!r.peakFlag
}
variants.push({variant,edits,convergence,convergenceOK,jump,results,adopt:flatOK&&results.every(x=>x.accept&&!x.capped)})

}
}
// All four variants compared using same 1 ms trapezoidal impulse convention.
// Bone weights are proxy load allocation, not pressure mat measurements.
function sampled(frames){
 const f=frames.filter(z=>Math.abs(1000*z.t-Math.round(1000*z.t))<1e-7)
 const path=f.slice(1).map((t,i)=>{const a=f[i].snap.Index,b=t.snap.Index
 return [i,i+1,a.pt&&b.pt?Math.hypot(...a.pt.map((v,k)=>v-b.pt[k])):null,a.N,b.N]})
 const split={}
 for(const digit of ['Thumb','Index','Middle','Ring']){
 let distal=0,middle=0
 for(let i=0;i<f.length;i++){
 const z=f[i].snap[digit],j=z.N*.001*(i===0||i===f.length-1 ? .5 : 1)
 distal+=j*z.distalWeight;middle+=j*(1-z.distalWeight)
 }
 split[digit]={distal,nonDistal:middle}
 }
 return {split,path}
}
const reference=source03.results.filter(r=>r.profile==='wide'&&!r.remove).map(r=>({...r,...sampled(JSON.parse(require('fs').readFileSync(__dirname+'/../support3d03/wide-'+(r.dt*1e6)+'-all.json','utf8')))}))
for(const z of variants)for(const t of z.results)t.sampled=sampled(t.frames)
console.log(JSON.stringify({reference,flat,flatOK,maxD,variants}))
