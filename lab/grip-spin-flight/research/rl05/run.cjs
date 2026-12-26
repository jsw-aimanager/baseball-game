// node run.cjs > result.json. One CPU-only synthetic planar experiment.
// RL05 frozen transfer, zero refitting. All 3 RL04 policies from fb009c85d9480e42d33b24b3819c4444b83c2fa9.
// q positive flexes toward ball, negative extends away from grip reference.
// Aggregate pivots, NOT anatomical angles. Synthetic stress envelopes in SI.
// Velocity caps bound active shortening torque, not contact-driven motion.
// Observe passive overspeed as failure. No state projection. Soft end stops.
const policies={"180523":[0.2296512752662356,0.35503879067332605,1.081342372284468,0.06388982721973399,0.16520931537197145,0.2883051018956533,0.2833928243621093,-0.2701289907043595,-0.4480862685444823,-0.02800221921058957,0.45838406296898365,-0.4985246989809154,0.19614235752516945,0.18019424394764305,-0.046392820319848815,-0.2155770659012956,0.1656120641340227,0.1324035826540954,0.08342434581342512,0.7235149045825857],"725017":[0.10113075680710548,0.2622110329218938,0.4891239219766107,0.5278411970740658,0.28933902303797004,0.2644123749449807,-1.0940229132374177,0.07741594322265806,0.07075790945864567,-0.0298190459158921,0.7339689797339435,-0.5380383845534321,-0.2204163018927971,0.10055749694088237,-0.2333952950132818,-0.05742965253264566,-0.6366679122840164,0.2317492314576872,0.0028088604522672807,0.3599103153532946],"927031":[-0.2289867236405299,0.3873955044341712,0.30073639740698244,0.16680331970260992,-0.1066396317070682,-0.3399195094360384,0.1422173273827104,0.264967258885968,-0.023091567096753696,0.23893348704224987,-0.04177361807259666,-0.22678655026901612,-0.14568767335764746,0.06026679607719728,0.49850185171100875,-0.149209163660127,-0.028940671253589262,-0.20768154442526032,0.03314610653249573,0.40634073221783634]}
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
// CEM episodic policy search. Residual may only REDUCE closing torque.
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
 let supported=true,free=false,frames=[],lastGap=0,preDrift=0,slip=[0,0],minN=Infinity
 let resultant=0,armWork=0,driveWork=0,positiveWork=0,drag=0,normalLoss=0,jointLoss=0,capErr=0,changed=0,contactEnergy=0
 for(let j=0;j<36;j++){
  // Prescribed moving frame; state policy has no clock or release command.
  const a=j<4?0:j<16?A:j<28?-A:0
  const base=actions[a<0?5:v<V-.15?2:0]
  const inputs=[1,a/A,clamp((v-V)*2,-1,1),clamp(w*R,-1,1),...pads.flatMap(p=>[Math.min(1,p.N/20),clamp(p.u/10,-1,1),clamp(p.q/.15,-1,1)])]
  const delta=[0,1].map(i=>mode==='feedback'?0:-.09*clamp(inputs.reduce((z,x,k)=>z+x*policy[i*10+k],0),0,1))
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
    // Per-pad residual only at positive load. Fixed baseline commands otherwise.
    commands[i]=clamp(base[i]+(N>0?delta[i]:0),-.22,1)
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
 return {envelope:env.name,brake,joint,within,resultant,Lz:I*w,ballEnergy,energyErr,armWork,driveWork,positiveWork,drag,normalLoss,jointLoss,changed,capErr,angle:Math.atan2(b,v)*180/Math.PI,mode,micro,depth,mu,A,supported,preDrift,minN,released:!!released,clean,v,b,w,over,peak,ghost,re,limit,slip,
  linearErr:Math.hypot(m*v-px,m*b-py),angularErr:Math.abs(I*w-h),pivotErr:Math.max(...pads.map(p=>Math.abs(p.net-J*p.u))),
  contacts:pads.map(p=>[p.entries,p.exits,p.imp]),frames:trace?frames:undefined}
}


// Budget 432 paired episodes + 12 zero friction, once. No model selection.
// Retain RL04 clean & matched normal/resultant peak caps, negative Lz,
// paired split means (higher v and -Lz, no worse absolute angle, drag or
// positive work), impulse errors <1e-10, capErr zero, energy <1% positive
// work and max residual decreasing with dt, mu=0 spin zero. Additionally
// require within, no new angle regressions and zero extension stop impacts.
// Compare no-braking vs braking for each controller on both envelopes.
// joint samples: end time,q,u,applied torque,total torque,N (forces at step start).
for(env of envelopes)for(brake of [false,true]){
 for(const seed of [null,...seeds]){
  policy=policies[seed]
  for(const c of [...unseen,...extra,...blind])for(const step of [100,50,25])
   tests.push({...episode(c,step,seed?'RL':'feedback',0,random,step===25),seed})
  if(seed)tests.push({...episode([.00065,0,88],25,'RL'),seed})
 }
}
console.log(JSON.stringify({envelopes,unseen,extra,blind,tests}))
