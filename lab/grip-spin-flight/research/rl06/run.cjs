// node run.cjs > result.json. One CPU-only synthetic planar experiment.
// RL06 state policy search. Original contact physics.
// q positive flexes toward ball, negative extends away from grip reference.
// Aggregate pivots, NOT anatomical angles. Synthetic stress envelopes in SI.
// Velocity caps bound active shortening torque, not contact-driven motion.
// Observe passive overspeed as failure. No state projection. Soft end stops.
const envelopes=[
 {name:"wide",ext:.16,flex:.34,Te:.22,Tf:1,We:16,Wf:24},
 {name:"tight",ext:.065,flex:.28,Te:.16,Tf:.8,We:10,Wf:18}]
let env,brake
// M14/15 opposing pads + ball; pivot-balanced drives (COM at moving pivot).
// D02 nominal skin-free spring slope and dashpot. No human fit or seam.
// Angular impulses at shared midpoint, translating support absorbs reaction.
const m=.145,R=.0366,I=.4*m*R*R,r=.012,L=.045,J=.000222
const actions=[[.65,.65],[.32,.32],[1,1],[0,0],[-.22,-.22],[-.22,.65],[.65,-.22],[.32,1],[1,.32]]
const seeds=[725017,927031,180523],runs=[],tests=[]
// CEM, signed residual.
// This is not a force clamp. All normal and resultant peaks independently audited.
const blind=[[.0006,.62,74],[.00077,.73,66],[.00082,.59,78]]
let policy=null,random
function rng(n){return ()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296)}
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x))
const cases=[[.00055,.55,60],[.00085,.75,80],[.0007,.65,70],[.00055,.75,80],[.00085,.55,60]]
const unseen=[[.00045,.48,65],[.00095,.82,75],[.00065,.7,88]]
const extra=[[.0005,.58,85],[.0009,.52,72],[.0008,.78,63]]
function episode([depth,mu,A],micro,mode,ep=0,rand=random,trace=false){
 const dt=micro/1e6,n=5000/micro,pads=[1,-1].map(s=>({s,q:0,u:0,on:false,exits:[],entries:[],N:0,imp:0,net:0}))
 const joint=pads.map(()=>({minQ:0,maxQ:0,fastE:0,fastF:0,Te:0,Tf:0,brakeJ:0,activeExtJ:0,first80:null,tip:null,stopEntry:null,overshoot:0}))
 let x=0,y=0,v=0,b=0,w=0,X=0,V=0,px=0,py=0,h=0,over=0,ghost=0,peak=0,limit=0,re=0,score=0,prev,act,unseenStates=0
 let initialLimit=false,supported=true,free=false,frames=[],lastGap=0,preDrift=0,slip=[0,0],minN=Infinity
 let resultant=0,armWork=0,driveWork=0,positiveWork=0,drag=0,normalLoss=0,jointLoss=0,capErr=0,changed=0,contactEnergy=0
 for(let j=0;j<36;j++){
  // Prescribed moving frame; state policy has no clock or release command.
  const a=j<4?0:j<16?A:j<28?-A:0
  const base=actions[a<0?5:v<V-.15?2:0]
  const delta=pads.map((p,i)=>{
    const E=(env.ext+p.q)/env.ext,F=(env.flex-p.q)/env.flex
    const f=[1,a/A,clamp((v-V)*2,-1,1),clamp(w*R,-1,1),p.on?1:0,p.N/20,pads[1-i].N/20,
      clamp(E,0,2)-1,clamp(F,0,2)-1,p.u/env.We,p.u/env.Wf,
      env.Te/.2-1,env.Tf-1,env.We/15-1,env.Wf/20-1,env.ext/.1-1,env.flex/.3-1,
      Math.max(0,.5-E),Math.max(0,.5-F)]
    return .24*Math.tanh(f.reduce((v,x,k)=>v+x*policy[i*f.length+k],0))
  })
  let cost=0,localDepth=0,commands
  for(let k=0;k<n;k++){
   const t=(j*n+k)*dt
   commands=[...base];contactEnergy=0
   let fx=0,fy=0,moment=0,closest=1
   for(let i=0;i<2;i++){
    const p=pads[i],s=p.s,rx=L*Math.cos(p.q),ry=-s*L*Math.sin(p.q)
    const dx=x-(X-L+rx),dy=y-(s*(R+r-depth)+ry),dist=Math.sqrt(dx*dx+dy*dy)
    const nx=dx/dist,ny=dy/dist,gap=dist-R-r,z=Math.max(0,-gap)
    const arm=R-z/2,ex=rx+(r-z/2)*nx,ey=ry+(r-z/2)*ny
    const ux=v+w*arm*ny-(V+s*p.u*ey),uy=b-w*arm*nx+s*p.u*ex
    const vn=ux*nx+uy*ny,vt=-ux*ny+uy*nx
    const N=z>0?Math.max(0,15500*z-28*vn):0,T=clamp(-65*vt,-mu*N,mu*N)
    // Residual drives unloaded pivots too.
    commands[i]=clamp(base[i]+delta[i],-.22,1)
    const d=joint[i],fraction=-p.q/env.ext
    // One hypothesis: unload extensor then recruit opposing torque near extension.
    // No timing/ball command. Blend from 40 to 80% of permitted excursion.
    const blend=brake&&commands[i]<0&&p.u<0?clamp((fraction-.4)/.4,0,1):0
    const request=(1-blend)*commands[i]+blend*Math.min(env.Tf,-.035*p.u)
    const lower=-env.Te*clamp(1+p.u/env.We,0,1),upper=env.Tf*clamp(1-p.u/env.Wf,0,1)
    commands[i]=clamp(request,lower,upper)
    if(blend>0&&commands[i]>0)d.brakeJ-=commands[i]*p.u*dt
    if(commands[i]<0&&p.u<0)d.activeExtJ+=commands[i]*p.u*dt
    d.Te=Math.max(d.Te,-commands[i]);d.Tf=Math.max(d.Tf,commands[i])
    if(commands[i]!==base[i])changed++
    drag-=T*vt*dt;normalLoss-=(N-15500*z)*vn*dt;contactEnergy+=.5*15500*z*z
    capErr=Math.max(capErr,Math.abs(T)-mu*N)
    resultant=Math.max(resultant,Math.sqrt(N*N+T*T))
    const u=N*nx-T*ny,f=N*ny+T*nx
    fx+=u;fy+=f;moment-=arm*T
    if(gap>0&&(N||T))ghost++
    if(N>0&&!p.on){if(p.entries.length)re++;p.entries.push(t)}
    if(!N&&p.on)p.exits.push(t)
    p.on=N>0;p.N=N;p.imp+=N*dt
    if(p.on)slip[i]+=Math.abs(vt)*dt
    if(j<4){minN=Math.min(minN,N);if(!p.on)supported=false}
    const excess=p.q-clamp(p.q,-env.ext,env.flex)
    const torque=commands[i]-2*p.q-.035*p.u+s*(ex*f-ey*u)-80*excess-(excess ? .12*p.u : 0)
    const power=commands[i]*p.u
    driveWork+=power*dt;positiveWork+=Math.max(0,power)*dt
    jointLoss+=(.035+(excess ? .12 : 0))*p.u*p.u*dt
    p.net+=torque*dt;p.u+=torque*dt/J;p.q+=p.u*dt
    const sample=[t+dt,p.q,p.u,commands[i],torque,N]
    if(p.q<d.minQ){d.minQ=p.q;d.tip=sample}
    if(!d.first80&&p.q<=-.8*env.ext)d.first80=sample
    if(!d.stopEntry&&p.q< -env.ext)d.stopEntry=sample
    if(j<4&&(p.q< -env.ext||p.q>env.flex||p.u< -env.We||p.u>env.Wf))initialLimit=true
    d.overshoot=Math.max(d.overshoot,-p.q-env.ext,p.q-env.flex)
    d.maxQ=Math.max(d.maxQ,p.q);d.fastE=Math.max(d.fastE,-p.u);d.fastF=Math.max(d.fastF,p.u)
    limit=Math.max(limit,Math.abs(p.q))
    closest=Math.min(closest,gap);peak=Math.max(peak,N);localDepth=Math.max(localDepth,z)
    cost+=commands[i]**2*dt
   }
   armWork+=fx*V*dt;positiveWork+=Math.max(0,fx*V)*dt
   lastGap=closest;px+=fx*dt;py+=fy*dt;h+=moment*dt
   x+=dt*(v+.5*fx*dt/m);y+=dt*(b+.5*fy*dt/m);v+=fx*dt/m;b+=fy*dt/m;w+=moment*dt/I
   X+=dt*(V+.5*a*dt);V+=a*dt
   if(j<4)preDrift=Math.max(preDrift,Math.hypot(x,y))
  }
  over=Math.max(over,localDepth)
  free=lastGap>.001&&x>X&&v>V
  if(trace)frames.push([j*5,delta,...commands,a,x-X,y,v,b,w,...pads.flatMap(p=>[p.q,p.u,p.N])])
 }
 const released=free&&pads.every(p=>!p.on&&p.exits.length)
 const clean=!!released&&supported&&re===0&&ghost===0&&limit<=.35&&over<=.002
 // Energy for ball + balanced rotary axes (prescribed translation excluded).
 const ballEnergy=.5*m*(v*v+b*b)+.5*I*w*w
 const energyErr=ballEnergy+contactEnergy+pads.reduce((sum,p)=>sum+.5*J*p.u**2+p.q**2+40*(p.q-clamp(p.q,-env.ext,env.flex))**2,0)-15500*depth**2-armWork-driveWork+drag+jointLoss+normalLoss
 const within=joint.every(d=>d.overshoot===0&&d.fastE<=env.We&&d.fastF<=env.Wf&&d.Te<=env.Te&&d.Tf<=env.Tf)
 return {initialLimit,envelope:env.name,brake,joint,within,resultant,Lz:I*w,ballEnergy,energyErr,armWork,driveWork,positiveWork,drag,normalLoss,jointLoss,changed,capErr,angle:Math.atan2(b,v)*180/Math.PI,mode,micro,depth,mu,A,supported,preDrift,minN,released:!!released,clean,v,b,w,over,peak,ghost,re,limit,slip,
  linearErr:Math.hypot(m*v-px,m*b-py),angularErr:Math.abs(I*w-h),pivotErr:Math.max(...pads.map(p=>Math.abs(p.net-J*p.u))),
  contacts:pads.map(p=>[p.entries,p.exits,p.imp]),frames:trace?frames:undefined}
}



// ext,flex,Te,Tf,We,Wf,depth,mu,A,brake; synthetic, separate from holdouts.
const train=[
 [.055,.26,.14,.74,9,16,.00055,.55,60,false],
 [.08,.29,.18,.84,12,19,.00085,.75,80,true],
 [.10,.31,.19,.9,14,21,.0007,.65,70,false],
 [.13,.32,.2,.94,15,22,.00055,.75,80,true],
 [.15,.33,.21,.96,17,23,.00085,.55,60,false],
 [.18,.35,.24,1,18,25,.00075,.68,73,true]]
function score(z){
 const violation=Math.max(...z.joint.map(d=>d.overshoot))
 return (z.released?4:-4)+(z.supported&&!z.initialLimit?1:-5)-(z.within?0:2)
   -200*violation-2*z.re-1000*Math.max(0,z.over-.002)
   +z.v-.06*z.w-4*Math.abs(z.b)-.25*z.drag-.1*z.positiveWork-.4*Math.max(0,z.peak-16)
   -(z.w>=0?1:0)
}
// Stop at 10 generations x 20 policies x 6 episodes x 3 seeds. 36 decisions each.
for(const seed of seeds){
 random=rng(seed)
 const gaussian=()=>Math.sqrt(-2*Math.log(1-random()))*Math.cos(2*Math.PI*random())
 let mean=Array(38).fill(0),sd=mean.map(()=>.35),best=null,history=[]
 for(let g=0;g<10;g++){
  const pop=[]
  for(let k=0;k<20;k++){
   policy=mean.map((x,j)=>x+sd[j]*gaussian())
   const all=train.map(([ext,flex,Te,Tf,We,Wf,d,mu,A,B])=>{
    env={name:'train',ext,flex,Te,Tf,We,Wf};brake=B
    return episode([d,mu,A],100,'train')
   })
   const scores=all.map(score),fitness=.5*Math.min(...scores)+.5*scores.reduce((s,x)=>s+x,0)/6
   const cand={policy,fitness}
   pop.push(cand);if(!best||fitness>best.fitness)best=cand
   history.push([fitness,policy,all.map(z=>[score(z),z.supported,z.initialLimit,z.released,z.within,z.clean,z.v,z.w,z.angle,z.peak,z.resultant,z.positiveWork,z.drag,z.energyErr,z.re])])
  }
  const elite=pop.sort((a,b)=>b.fitness-a.fitness).slice(0,5)
  mean=mean.map((_,j)=>elite.reduce((v,x)=>v+x.policy[j]/5,0))
  sd=sd.map((_,j)=>Math.max(.025,Math.sqrt(elite.reduce((v,x)=>v+(x.policy[j]-mean[j])**2/5,0))))
 }
 runs.push({seed,best,history})
}
// Use archived RL05 comparators 05858a76728d5f77cadbbbbb33f4084c3620ef4c.
// Retain all RL05 gates; missing paired releases cannot pass. Require clean,
// within, no initial limit, negative spin, no peak or direction regression.
// Same paired split v, Lz, drag, positive work and numerical checks as RL04.
for(env of envelopes)for(brake of [false,true])for(const {seed,best} of runs){
 policy=best.policy
 for(const c of [...unseen,...extra,...blind])for(const step of [100,50,25])
  tests.push({...episode(c,step,'RL06',0,random,step===25),seed})
 tests.push({...episode([.00065,0,88],25,'RL06'),seed})
}
console.log(JSON.stringify({train,envelopes,unseen,extra,blind,runs,tests}))
