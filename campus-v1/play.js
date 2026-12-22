import {catchAir,penAir} from './flight.mjs'
export const dt=.002
const R=catchAir.R
const inside=(s,x,y,z,r)=>Math.abs(x-s.x)<s.a+r&&Math.abs(y-s.y)<s.b+r&&Math.abs(z-s.z)<s.c+r
export function game(sites,solids){
 const p={x:0,z:33,yaw:0,tilt:0,eye:1.65,site:null,held:true,ball:null,reach:0,low:false,
   caught:0,pitches:0,msg:'',ttl:0,returnIn:0}
 const say=t=>{p.msg=t;p.ttl=1.6}
 const distance=s=>Math.hypot(p.x-s.x,p.z-s.z)
 function exit(){
   p.site=null;p.low=false;p.eye=1.65;p.reach=0
   say('자유 이동')
 }
 function action(){
   if(p.site)return exit()
   if(!p.held)return say('먼저 공을 회수하세요')
   p.site=sites.find(s=>distance(s)<1.8)||null
   if(p.site)say(p.site.name)
 }
 function launch(x,y,z,yaw,angle,back=false,site=p.site){
   const air=site.kind==='catch'?catchAir:penAir
   const speed=100/3.6,rad=1500*Math.PI/30
   const params={preset:'four',phase:180,drag:.34,seam:.07,seamOn:true,aeroModel:'D',spinDecay:true,
     angularVelocity:[rad*Math.cos(yaw),0,-rad*Math.sin(yaw)]}
   const horizontal=speed*Math.cos(angle)
   const state={t:0,p:[x,y,z],v:[-Math.sin(yaw)*horizontal,speed*Math.sin(angle),-Math.cos(yaw)*horizontal],q:air.initial(params),distance:0}
   p.ball={air,params,state,back,from:site,loose:false}
   p.held=false
 }
 function release(){
   if(!p.site||!p.held)return
   launch(p.x,p.eye,p.z,p.yaw,p.tilt+.061)
   if(p.site.kind==='pitch')p.pitches++
   say('송구')
 }
 function pickup(){
   if(!p.ball?.loose)return
   const [x,y,z]=p.ball.state.p
   if(Math.hypot(p.x-x,p.z-z)>1.55||y>2.1)return
   for(let i=1;i<20;i++){
     const t=i/20
     if(solids.some(s=>inside(s,p.x+(x-p.x)*t,1+(y-1)*t,p.z+(z-p.z)*t,.012)))return
   }
   p.ball=null;p.held=true;say('공 회수')
 }
 function step(keys){
   p.ttl-=dt;p.reach=Math.max(0,p.reach-dt)
   p.yaw+=((+keys.has('ArrowLeft'))-keys.has('ArrowRight'))*dt*1.5
   p.tilt=Math.max(-1.3,Math.min(1.3,p.tilt+((+keys.has('ArrowUp'))-keys.has('ArrowDown'))*dt))
   const dx=+keys.has('KeyD')-keys.has('KeyA'),dz=+keys.has('KeyS')-keys.has('KeyW')
   const v=dt*(keys.has("KeyX")?.75:p.low?2:keys.has('Space')?8:4.4)/Math.max(1,Math.hypot(dx,dz))
   const free=(x,z)=>!solids.some(s=>s.y-s.b<1.83&&s.y+s.b>0&&Math.abs(x-s.x)<s.a+.28&&Math.abs(z-s.z)<s.c+.28)
   const nx=p.x+v*(dx*Math.cos(p.yaw)+dz*Math.sin(p.yaw)),nz=p.z+v*(dz*Math.cos(p.yaw)-dx*Math.sin(p.yaw))
   if(free(nx,p.z))p.x=nx
   if(free(p.x,nz))p.z=nz
   if(p.site&&distance(p.site)>2.2)exit()
   p.eye=p.low?.98:1.65
   if(p.returnIn>0&&(p.returnIn-=dt)<=0){
     const s=p.returnSite
     // Fixed return direction, independent of the player's current position.
     launch(s.x,1.65,s.z-s.len,Math.PI,s.kind==='catch'?.061:.077,true,s)
     p.returnIn=0
   }
   const b=p.ball
   if(!b||b.dead)return
   const prev=b.state.p.slice()
   if(!b.rolling)b.state=b.air.flightStep(b.state,dt,b.params)
   const {p:q,v:u}=b.state
   if(b.rolling){
     for(const i of [0,2]){q[i]+=u[i]*dt;u[i]*=.992}
     if(Math.hypot(...u)<.08){b.dead=true;return}
   }
   for(const s of solids){
     if(!inside(s,...q,R))continue
     const offsets=[s.x,s.y,s.z],bounds=[s.a,s.b,s.c]
     const i=prev.findIndex((n,j)=>Math.abs(n-offsets[j])>=bounds[j]+R)
     if(i<0)continue
     q[i]=offsets[i]+Math.sign(prev[i]-offsets[i])*(bounds[i]+R+.0001)
     u[i]*=s.soft?-.075:-.38
     if(i===1&&q[1]>s.y&&Math.abs(u[1])<.45){b.dead=true;b.out=q[1]>2.1}
     if(s.soft){u[0]*=.42;u[2]*=.42;u[1]=Math.min(0,u[1])}
     b.loose=true
   }
   if(q[1]<=R&&u[1]<0){
     q[1]=R;u[1]*=-.34;u[0]*=.58;u[2]*=.58;b.loose=true
     if(u[1]<.55){u[1]=0;b.rolling=true}
   }
   if(Math.abs(q[0]+41)>106||q[2]<-81||q[2]>65||(q[1]>2.1&&b.rolling)){
     b.dead=b.out=true;say('장외 · B 예비공');return
   }
   if(b.loose)return
   const s=b.from
   if(!b.back&&Math.hypot(q[0]-s.x,q[1]-(s.kind==='catch'?1.4:1.08),q[2]-s.z+s.len)<.245){
     p.ball=null;p.returnSite=s;p.returnIn=.65;say('파트너 포구 · Shift 준비')
   }else if(b.back&&p.site===s&&p.reach>0&&Math.hypot(q[0]-p.x+.45*Math.sin(p.yaw),q[1]-p.eye+.22,q[2]-p.z+.45*Math.cos(p.yaw))<.24){
     p.ball=null;p.held=true;p.caught++;say('포구 성공')
   }else if(!b.back&&q[2]<s.z-s.len-.35||b.back&&q[2]>s.z+.4||b.state.t>1.8){
     b.loose=true;say('놓침 · 공 쪽으로 이동')
   }
 }
 return {p,step,action,release,pickup,distance}
}
