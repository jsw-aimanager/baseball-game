// node run.cjs > result.json. One CPU-only synthetic planar experiment.
// Frozen: 1200 Q-learning episodes. No selection on tests. Unit SI.
// M14/15 opposing pads + ball; pivot-balanced drives (COM at moving pivot).
// D02 nominal skin-free spring slope and dashpot. No human fit or seam.
// Angular impulses at shared midpoint, translating support absorbs reaction.
const m=.145,R=.0366,I=.4*m*R*R,r=.012,L=.045,J=.000222
const actions=[[.65,.65],[.32,.32],[1,1],[0,0],[-.22,-.22],[-.22,.65],[.65,-.22],[.32,1],[1,.32]]
const trainN=1200,seed=725017,Q={},visits={},history=[],tests=[]
function rng(n){return ()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296)}
const random=rng(seed),clamp=(x,l,h)=>Math.max(l,Math.min(h,x))
const cases=[[.00055,.55,60],[.00085,.75,80],[.0007,.65,70],[.00055,.75,80],[.00085,.55,60]]
const unseen=[[.00045,.48,65],[.00095,.82,75],[.00065,.7,88]]
function episode([depth,mu,A],micro,mode,ep=0,rand=random,trace=false){
 const dt=micro/1e6,n=5000/micro,pads=[1,-1].map(s=>({s,q:0,u:0,on:false,exits:[],entries:[],N:0,imp:0,net:0}))
 let x=0,y=0,v=0,b=0,w=0,X=0,V=0,px=0,py=0,h=0,over=0,ghost=0,peak=0,limit=0,re=0,score=0,prev,act,unseenStates=0
 let supported=true,free=false,frames=[],lastGap=0,preDrift=0,slip=[0,0],minN=Infinity
 const learn=mode==='Qtrain',bins=z=>z<-.25?0:z>.25?2:1
 function update(target){if(!learn||!prev)return
  const key=prev+':'+act,count=visits[key]=(visits[key]||0)+1
  Q[prev][act]+=Math.max(.045,.45/Math.sqrt(1+count/8))*(target-Q[prev][act])}
 for(let j=0;j<36;j++){
  // Prescribed moving frame; state policy has no clock or release command.
  const a=j<4?0:j<16?A:j<28?-A:0
  const key=[Math.sign(a),V>1?1:0,pads[0].on*1+pads[1].on*2,bins(v-V),bins(w/50),x-X<-.002?0:x-X>.002?2:1].join('/')
  if(learn&&!Q[key])Q[key]=Array(actions.length).fill(0)
  const vals=Q[key];if(!vals)unseenStates++
  const greedy=vals?vals.indexOf(Math.max(...vals)):0
  act=learn?(rand()<.05+.7*(1-ep/trainN)?Math.floor(rand()*actions.length):greedy):
    mode==='random'?Math.floor(rand()*actions.length):mode==='feedback'?(a<0?5:v<V-.15?2:0):
    mode==='fixed'?0:greedy
  prev=key
  const oldRe=re,oldLimit=limit
  let cost=0,localDepth=0,commands
  for(let k=0;k<n;k++){
   const t=(j*n+k)*dt, tau=clamp((t-.107)/.033,0,1)
   // D02 timing-only proxy for active opposition withdrawal; never removes contact.
   commands=mode==='schedule'?[.65*(1-.76*tau**3*(10-15*tau+6*tau)),.65]:actions[act]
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
  let reward=-cost*3-.08*Math.max(0,localDepth*1000-1.25)-.6*(re-oldRe)-10*Math.max(0,limit-Math.max(.35,oldLimit))
  if(a>0)reward-=.07*Math.abs(V-v)+.08*pads.filter(p=>!p.on).length
  if(j===35)reward+=free&&supported?clamp(v,0,6)+.6*clamp(w/40,-1,1)-2*Math.abs(b):-4
  score+=reward
  if(trace)frames.push([j*5,act,...commands,a,x-X,y,v,b,w,...pads.flatMap(p=>[p.q,p.u,p.N]),reward])
  if(learn){
   const na=j+1<4?0:j+1<16?A:j+1<28?-A:0
   const next=[Math.sign(na),V>1?1:0,pads[0].on*1+pads[1].on*2,bins(v-V),bins(w/50),x-X<-.002?0:x-X>.002?2:1].join('/')
   update(reward+(j===35?0:.97*Math.max(...(Q[next]||[0]))))
  }
 }
 const released=free&&pads.every(p=>!p.on&&p.exits.length)
 const clean=!!released&&supported&&re===0&&ghost===0&&limit<=.35&&over<=.002
 return {mode,micro,depth,mu,A,score,supported,preDrift,minN,released:!!released,clean,v,b,w,over,peak,ghost,re,limit,slip,
  linearErr:Math.hypot(m*v-px,m*b-py),angularErr:Math.abs(I*w-h),pivotErr:Math.max(...pads.map(p=>Math.abs(p.net-J*p.u))),
  contacts:pads.map(p=>[p.entries,p.exits,p.imp]),unseenStates,frames:trace?frames:undefined}
}
for(let i=0;i<trainN;i++){let z=episode(cases[i%cases.length],100,'Qtrain',i);history.push([z.score,z.clean,z.v,z.w,z.over,z.re])}
for(const c of unseen)for(const step of [100,50,25])for(const mode of ['fixed','schedule','feedback','random','Q']){
 for(let k=0;k<(mode==='random'?5:1);k++)tests.push({...episode(c,step,mode,0,rng(9101+k),step===25&&mode==='Q'),k})
}
const zero=episode([.00065,0,88],25,'Q')
console.log(JSON.stringify({seed,trainN,cases,unseen,actions,Q,history,tests,zero}))
