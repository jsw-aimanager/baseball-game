// node run.cjs > result.json. One CPU-only synthetic planar experiment.
// Frozen: 1200 state-policy search episodes per seed. No selection on tests. Unit SI.
// M14/15 opposing pads + ball; pivot-balanced drives (COM at moving pivot).
// D02 nominal skin-free spring slope and dashpot. No human fit or seam.
// Angular impulses at shared midpoint, translating support absorbs reaction.
const m=.145,R=.0366,I=.4*m*R*R,r=.012,L=.045,J=.000222
const actions=[[.65,.65],[.32,.32],[1,1],[0,0],[-.22,-.22],[-.22,.65],[.65,-.22],[.32,1],[1,.32]]
const trainN=1200,seeds=[725017,927031,180523],runs=[],tests=[]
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
    const excess=p.q-clamp(p.q,-.35,.35)
    const torque=commands[i]-2*p.q-.035*p.u+s*(ex*f-ey*u)-80*excess-(excess ? .12*p.u : 0)
    const power=commands[i]*p.u
    driveWork+=power*dt;positiveWork+=Math.max(0,power)*dt
    jointLoss+=(.035+(excess ? .12 : 0))*p.u*p.u*dt
    p.net+=torque*dt;p.u+=torque*dt/J;p.q+=p.u*dt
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
 const energyErr=ballEnergy+contactEnergy+pads.reduce((sum,p)=>sum+.5*J*p.u**2+p.q**2+40*Math.max(0,Math.abs(p.q)-.35)**2,0)-15500*depth**2-armWork-driveWork+drag+jointLoss+normalLoss
 return {resultant,Lz:I*w,ballEnergy,energyErr,armWork,driveWork,positiveWork,drag,normalLoss,jointLoss,changed,capErr,angle:Math.atan2(b,v)*180/Math.PI,mode,micro,depth,mu,A,supported,preDrift,minN,released:!!released,clean,v,b,w,over,peak,ghost,re,limit,slip,
  linearErr:Math.hypot(m*v-px,m*b-py),angularErr:Math.abs(I*w-h),pivotErr:Math.max(...pads.map(p=>Math.abs(p.net-J*p.u))),
  contacts:pads.map(p=>[p.entries,p.exits,p.imp]),frames:trace?frames:undefined}
}

// Same physics and hard checks as RL03. Hypothesis: optimize WORST paired
// objective over training conditions, with unilateral unloading and no credit
// for force/energy violations. No test condition in fitting or model choice.
const refs=cases.map(c=>episode(c,100,'feedback'))
function assess(z,f){
 const dv=z.v/f.v-1,dL=(f.Lz-z.Lz)/Math.max(Math.abs(f.Lz),1e-8)
 const violation=Math.max(0,z.peak/f.peak-1,z.resultant/f.resultant-1,
  z.positiveWork/f.positiveWork-1,z.drag/f.drag-1,Math.abs(z.angle)/Math.max(.01,Math.abs(f.angle))-1)
 if(!z.clean||z.capErr||z.Lz>=0)return -100-Math.abs(dL)
 return Math.min(dv,dL)-8*violation
}
for(const seed of seeds){
 random=rng(seed)
 const gaussian=()=>Math.sqrt(-2*Math.log(1-random()))*Math.cos(2*Math.PI*random())
 let mean=Array(20).fill(0),sd=mean.map(()=>.35),best=null,history=[]
 for(let g=0;g<12;g++){
  const pop=[]
  for(let k=0;k<20;k++){
   policy=mean.map((x,j)=>x+sd[j]*gaussian())
   const all=cases.map(c=>episode(c,100,'learn'))
   const scores=all.map((z,j)=>assess(z,refs[j])),fitness=Math.min(...scores)
   const cand={policy,fitness}
   pop.push(cand);if(!best||fitness>best.fitness)best=cand
   history.push([fitness,policy,all.map(z=>[z.clean,z.v,z.w,z.angle,z.peak,z.resultant,z.positiveWork,z.drag,z.energyErr,z.re])])
  }
  const elite=pop.sort((a,b)=>b.fitness-a.fitness).slice(0,5)
  mean=mean.map((_,j)=>elite.reduce((v,x)=>v+x.policy[j]/5,0))
  sd=sd.map((_,j)=>Math.max(.025,Math.sqrt(elite.reduce((v,x)=>v+(x.policy[j]-mean[j])**2/5,0))))
 }
 runs.push({seed,best,history})
}
// Stop after 3 seeds, no retuning. Audit all seeds separately on each split.
// Every pair clean, w negative, normal and resultant <= matched reference
// (+1e-9 N roundoff). Require paired block mean v and -Lz both greater,
// mean |angle|, drag, positiveWork no greater. Impulse errors <1e-10,
// capErr=0, |energyErr| below 1% positive work with decreasing max on
// timestep halving. Zero friction zero spin. Blind is extra coverage.
// One failed gate => reject; three steps per physical case are not independent.
for(const {seed,best} of runs){
 policy=best.policy
 for(const c of [...unseen,...extra,...blind])for(const step of [100,50,25])
  for(const mode of seed===seeds[0]?['feedback','RL']:['RL'])
   tests.push({...episode(c,step,mode,0,random,step===25),seed:mode==='RL'?seed:null})
 tests.push({...episode([.00065,0,88],25,'RL'),seed})
}
console.log(JSON.stringify({trainN,cases,refs,unseen,extra,blind,runs,tests}))
