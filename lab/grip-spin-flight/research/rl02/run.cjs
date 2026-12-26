// node run.cjs > result.json. One CPU-only synthetic planar experiment.
// Frozen: 1200 episodes per seed; only post-contact torque is learned. No selection on tests. Unit SI.
// M14/15 opposing pads + ball; pivot-balanced drives (COM at moving pivot).
// D02 nominal skin-free spring slope and dashpot. No human fit or seam.
// Angular impulses at shared midpoint, translating support absorbs reaction.
const m=.145,R=.0366,I=.4*m*R*R,r=.012,L=.045,J=.000222
const actions=[[.65,.65],[.32,.32],[1,1],[0,0],[-.22,-.22],[-.22,.65],[.65,-.22],[.32,1],[1,.32]]
const trainN=1200,seeds=[725017,927031],tests=[],runs=[],choices=[null,0,-.1,.1,-.22,.22,.4,.65];let Q,visits,random
function rng(n){return ()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296)}
const clamp=(x,l,h)=>Math.max(l,Math.min(h,x))
const cases=[[.00055,.55,60],[.00085,.75,80],[.0007,.65,70],[.00055,.75,80],[.00085,.55,60]]
const unseen=[[.00045,.48,65],[.00095,.82,75],[.00065,.7,88]]
function episode([depth,mu,A],micro,mode,ep=0,rand=random,trace=false){
 const dt=micro/1e6,n=5000/micro,pads=[1,-1].map(s=>({s,q:0,u:0,on:false,exits:[],entries:[],N:0,imp:0,net:0}))
 let x=0,y=0,v=0,b=0,w=0,X=0,V=0,px=0,py=0,h=0,over=0,ghost=0,peak=0,limit=0,re=0,score=0,prev,act,unseenStates=0
 let supported=true,free=false,frames=[],lastGap=0,preDrift=0,slip=[0,0],minN=Infinity
 // Shared Q, separate local observations. No intervention while loaded.
 const learn=mode==='Qtrain',bin=(z,w)=>z<-w?-2:z<-.1*w?-1:z>.99*w?2:z>.1*w?1:0
 const eligible=()=>pads.every(p=>!p.on&&p.exits.length>0)
 function state(i,t){const p=pads[i],o=pads[1-i]
  return [i,bin(p.q,.12),bin(p.u,6),Math.sign(o.u),p.entries.length>1?1:0,
    t-p.exits.at(-1)<.010?0:1,p.exits.at(-1)<o.exits.at(-1)?0:1].join('/')}
 let start=null,time=0,u2=0,postPeak=0,tv=0,oldCmd=[0,0],endU,changes=0,postEffort=0
 for(let j=0;j<36;j++){
  const a=j<4?0:j<16?A:j<28?-A:0,act=a<0?5:v<V-.15?2:0
  const active=eligible(),keys=active?[state(0,j*.005),state(1,j*.005)]:[]
  if(active&&start===null)start=j*.005
  const idx=keys.map(key=>{
    if(learn&&!Q[key])Q[key]=choices.map(()=>0)
    if(!Q[key]){unseenStates++;return 0}
    return learn&&rand()<.04+.65*(1-ep/trainN)?Math.floor(rand()*choices.length):Q[key].indexOf(Math.max(...Q[key]))
  })
  const cmd=actions[act].map((f,i)=>!active||mode==='feedback'?f:mode==='passive'?0:(choices[idx[i]]??f))
  const stage=[0,0]
  if(active)for(let i=0;i<2;i++){tv+=Math.abs(cmd[i]-oldCmd[i]);stage[i]+=.08*(cmd[i]-oldCmd[i])**2;if(cmd[i]!==actions[act][i])changes++}
  oldCmd=cmd
  const oldRe=re,oldLimit=limit
  let cost=0,localDepth=0,commands
  for(let k=0;k<n;k++){
   const t=(j*n+k)*dt
   commands=cmd
   if(active)time+=dt
   let fx=0,fy=0,moment=0,closest=1
   for(let i=0;i<2;i++){
    const p=pads[i],s=p.s,rx=L*Math.cos(p.q),ry=-s*L*Math.sin(p.q)
    const dx=x-(X-L+rx),dy=y-(s*(R+r-depth)+ry),dist=Math.sqrt(dx*dx+dy*dy)
    const nx=dx/dist,ny=dy/dist,gap=dist-R-r,z=Math.max(0,-gap)
    const arm=R-z/2,ex=rx+(r-z/2)*nx,ey=ry+(r-z/2)*ny
    const ux=v+w*arm*ny-(V+s*p.u*ey),uy=b-w*arm*nx+s*p.u*ex
    const vn=ux*nx+uy*ny,vt=-ux*ny+uy*nx
    const N=z>0?Math.max(0,15500*z-28*vn):0,T=clamp(-65*vt,-mu*N,mu*N)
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
    p.net+=torque*dt;p.u+=torque*dt/J;p.q+=p.u*dt
    if(active){
     u2+=p.u*p.u*dt;postPeak=Math.max(postPeak,Math.abs(p.u));postEffort+=dt*commands[i]**2
     stage[i]+=(.012*p.u**2+4*p.q**2+.12*commands[i]**2)/n
    }
    limit=Math.max(limit,Math.abs(p.q))
    closest=Math.min(closest,gap);peak=Math.max(peak,N);localDepth=Math.max(localDepth,z)
    cost+=commands[i]**2*dt
   }
   lastGap=closest;px+=fx*dt;py+=fy*dt;h+=moment*dt
   x+=dt*(v+.5*fx*dt/m);y+=dt*(b+.5*fy*dt/m);v+=fx*dt/m;b+=fy*dt/m;w+=moment*dt/I
   X+=dt*(V+.5*a*dt);V+=a*dt
   if(j<4)preDrift=Math.max(preDrift,Math.hypot(x,y))
  }
  over=Math.max(over,localDepth)
  free=lastGap>.001&&x>X&&v>V
  let reward=0
  if(active)for(let i=0;i<2;i++){
   const p=pads[i],key=keys[i],id=idx[i],z=-stage[i]-5*(re-oldRe)-100*Math.max(0,limit-Math.max(.35,oldLimit))-(j===35?.08*p.u**2+8*p.q**2:0)
   reward+=z
   if(learn){
    const k=key+'|'+id,cnt=visits[k]=(visits[k]||0)+1
    const future=j===35||!eligible()?0:Math.max(...(Q[state(i,(j+1)*.005)]||[0]))
    Q[key][id]+=Math.max(.035,.45/Math.sqrt(1+cnt/8))*(z+.97*future-Q[key][id])
   }
  }
  score+=reward
  if(trace)frames.push([j*5,act,...commands,a,x-X,y,v,b,w,...pads.flatMap(p=>[p.q,p.u,p.N]),reward,idx])
 }
 const released=free&&pads.every(p=>!p.on&&p.exits.length)
 const clean=!!released&&supported&&re===0&&ghost===0&&limit<=.35&&over<=.002
 return {start,time,rms:time?Math.sqrt(u2/(2*time)):null,endSpeed:Math.hypot(...pads.map(p=>p.u)),endQ:pads.map(p=>p.q),postPeak,tv,changes,postEffort,mode,micro,depth,mu,A,score,supported,preDrift,minN,released:!!released,clean,v,b,w,over,peak,ghost,re,limit,slip,
  linearErr:Math.hypot(m*v-px,m*b-py),angularErr:Math.abs(I*w-h),pivotErr:Math.max(...pads.map(p=>Math.abs(p.net-J*p.u))),
  contacts:pads.map(p=>[p.entries,p.exits,p.imp]),unseenStates,frames:trace?frames:undefined}
}
// Frozen comparison: clean all nine per seed, same ball and contacts,
// lower post-unload RMS and terminal speed for every pair vs feedback.
// Also report torque variation and compare zero drive, including regressions.
// 36 decisions, 180ms. RMS starts first decision with both unloaded after support.
for(const seed of seeds){
 Q={};visits={};random=rng(seed);const history=[]
 for(let i=0;i<trainN;i++){let z=episode(cases[i%cases.length],100,'Qtrain',i);history.push([z.score,z.clean,z.rms,z.endSpeed,z.limit,z.re])}
 runs.push({seed,Q,history})
 for(const c of unseen)for(const step of [100,50,25]){
  for(const mode of seed===seeds[0]?['feedback','passive','Q']:['Q'])
   tests.push({...episode(c,step,mode,0,random,true),seed:mode==='Q'?seed:null})
 }
}
console.log(JSON.stringify({trainN,cases,unseen,choices,runs,tests}))
