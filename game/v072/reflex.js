// A one-shot, finite-speed hand movement. This module never changes the ball.
window.ReflexCatch=(()=>{
 const add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),len=a=>Math.hypot(...a),unit=a=>mul(a,1/Math.max(1e-9,len(a)));
 const POCKET_RADIUS=.075;
 function plan({p,v,pocket,shoulder,handOffset,intent,reach=.533,travel=.35,windowMs=240,speed=2.4,path=null,eye=pocket}){
  if(path){
   const initial=sub(p,eye),toward=dot(sub(p,pocket),v),failures={},candidates=[];
   if(windowMs<=0)return {ok:false,reason:'time-window',windowMs,travel};
   if(dot(unit(initial),unit(intent))<.05)return {ok:false,reason:toward>0?'late-or-behind':'outside-view',windowMs,travel};
   for(const sample of path){const {goal,t}=sample,shift=sub(goal,pocket),distance=len(shift),armDistance=len(sub(sub(goal,handOffset),shoulder));let reason=null;
    if(distance>travel)reason='travel';
    else if(armDistance>reach)reason='arm-reach';
    else if(distance>speed*t)reason='hand-speed';
    if(reason)failures[reason]=(failures[reason]||0)+1;else candidates.push({goal,t,distance,armDistance});
   }
   // Choose the least displacement actually reachable in this tap's finite window.
   candidates.sort((a,b)=>a.distance-b.distance||a.t-b.t);
   const best=candidates[0],metrics={sampleCount:path.length,failures,windowMs,travel,reach,speed};
   if(best)return {ok:true,...best,...metrics};
   return {ok:false,reason:Object.entries(failures).sort((a,b)=>b[1]-a[1])[0]?.[0]||'time-window',...metrics};
  }
  const delta=sub(p,pocket),vv=dot(v,v),t=vv>1e-6?-dot(delta,v)/vv:0;
  if(t<-.02)return {ok:false,reason:'late'};
  if(t>windowMs/1000)return {ok:false,reason:'early'};
  const dt=Math.max(0,Math.min(t,.18)),goal=add(p,mul(v,dt));if(p[1]>.15||Math.abs(v[1])>.2)goal[1]-=.5*9.80665*dt*dt;goal[1]=Math.max(.075,goal[1]);const shift=sub(goal,pocket),distance=len(shift);
  if(distance>travel)return {ok:false,reason:'travel'};
  if(dot(unit(delta),unit(intent))<-.15)return {ok:false,reason:'intent'};
  if(len(sub(sub(goal,handOffset),shoulder))>reach)return {ok:false,reason:'arm-reach'};
  if(distance>speed*Math.max(.025,t)+POCKET_RADIUS)return {ok:false,reason:'hand-speed'};
  return {ok:true,goal,t,distance,speed,windowMs};
 }
 function advance(from,to,speed,dt){const d=sub(to,from),n=len(d);return add(from,mul(d,Math.min(1,speed*dt/Math.max(n,1e-9))))}
 return {POCKET_RADIUS,plan,advance};
})();
