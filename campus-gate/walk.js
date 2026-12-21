// Free walk and pickup only, extracted from campus-v1/play.js.
export const dt=.002
const inside=(s,x,y,z,r)=>Math.abs(x-s.x)<s.a+r&&Math.abs(y-s.y)<s.b+r&&Math.abs(z-s.z)<s.c+r
export function game(sites,solids){
 const p={x:0,z:33,yaw:0,tilt:0,eye:1.65,site:null,held:true,ball:null,reach:0,low:false,
   caught:0,pitches:0,msg:'',ttl:0,returnIn:0}
 const say=t=>{p.msg=t;p.ttl=1.6}
 const distance=s=>Math.hypot(p.x-s.x,p.z-s.z)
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
   p.eye=1.65
 }
 return {p,step,pickup,distance}
}
