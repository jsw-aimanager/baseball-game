/* Procedural throwing proxy. SI, deterministic event-time release; no target solving/randomness. */
(function initializeThrow(root){
'use strict';const P=root.BallPhysics,DT=.001,clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x);};
function rotate(v,aim){const [x,y,z]=v,c=Math.cos(aim.pitch),s=Math.sin(aim.pitch),yy=y*c-z*s,zz=y*s+z*c;return [x*Math.cos(aim.yaw)-zz*Math.sin(aim.yaw),yy,x*Math.sin(aim.yaw)+zz*Math.cos(aim.yaw)];}
function multiply(a,b){return [a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];}
function pose(phase,aim){
 const r=clamp(phase,0,1),theta=.3+2.5*smooth(r),thetaDot=phase>=0&&phase<=1?2.5*6*r*(1-r)/.42:0;
 const stride=.22*smooth(r/.35),strideV=r>0&&r<.35?-.22*6*(r/.35)*(1-r/.35)/(.35*.42):0;
 const bob=-.035*Math.sin(Math.PI*r),bobV=phase>=0&&phase<=1?-.035*Math.PI*Math.cos(Math.PI*r)/.42:0;
 const origin=[0,1.45+bob,18.6-stride],point=v=>P.add(origin,rotate(v,aim));
 const hand=point([.18+.04*Math.cos(theta),.55*Math.sin(theta),.55*Math.cos(theta)]);
 const velocity=P.add(rotate([-.04*Math.sin(theta)*thetaDot,.55*Math.cos(theta)*thetaDot,-.55*Math.sin(theta)*thetaDot],aim),[0,bobV,strideV]);
 return {phase,hand,velocity,shoulder:point([.18,0,0]),elbow:point([.32,-.10+.22*Math.sin(theta-.5),.27*Math.cos(theta-.5)]),eye:[0,1.65+bob,19.3-stride],foot:[-.17,.035,18.6-stride-.23]};
}
function release(p,aim,strength,stepMs,releaseMs){
 if(![aim.yaw,aim.pitch,strength,stepMs,releaseMs].every(Number.isFinite)||strength<.4||strength>1||Math.abs(aim.yaw)>.75||Math.abs(aim.pitch)>.65)throw Error('송구 입력 범위 오류');
 const phase=(releaseMs-stepMs)/420;if(phase<.2||phase>1)throw Error('가속 구간 밖에서 놓아 취소했습니다.');
 const hand=pose(phase,aim),v=P.scale(hand.velocity,7*strength),speed=P.length(v);
 if(speed<1)throw Error('릴리스 속도가 부족합니다.');
 if(v[2]>=-.1){const c=Math.cos(aim.pitch),s=Math.sin(aim.pitch);v[0]=speed*Math.sin(aim.yaw)*c;v[1]=speed*s;v[2]=-speed*Math.cos(aim.yaw)*c}
 const omega=rotate(P.spin(p),aim),n=P.length(omega),params={...p,axis:n?Math.atan2(omega[1],omega[0])*180/Math.PI:0,gyro:n?Math.asin(clamp(omega[2]/n,-1,1))*180/Math.PI:0,speed:P.length(v)*3.6};
 const qAim=multiply([0,Math.sin(-aim.yaw/2),0,Math.cos(aim.yaw/2)],[Math.sin(aim.pitch/2),0,0,Math.cos(aim.pitch/2)]);
 return {releaseMs,stepMs,phase,strength,aim:{...aim},params,angularVelocity:omega,reference:{x:p.tx,y:p.ty},initial:{t:0,p:[...hand.hand],v,q:multiply(qAim,P.initial(p)),distance:0}};
}
function runner(snapshot){
 const params={...snapshot.params,ground:false},backWall=Number.isFinite(snapshot.params.distance)?Math.min(-8,snapshot.params.distance-27):-8,walls=[[-2,0], [2,0],[backWall,2]];
 let state=JSON.parse(JSON.stringify(snapshot.initial)),samples=[{...state,f:P.forces(state.v,state.q,params)}],reason=null,arrival=null,contact=null,grounded=false;
 function event(h,coordinate,value,positive){
  let lo=0,hi=h;for(let i=0;i<35;i++){const mid=(lo+hi)/2,pos=P.step(state,mid,params).p[coordinate];if(positive?pos<value:pos>value)lo=mid;else hi=mid;}
  return P.step(state,(lo+hi)/2,params);
 }
 function rolling(from,dt){
  const decay=Math.exp(-2.8*dt),vx=from.v[0]*decay,vz=from.v[2]*decay;
  const v=[vx,0,vz],p=[from.p[0]+(from.v[0]+vx)*dt/2,P.R,from.p[2]+(from.v[2]+vz)*dt/2];
  return {t:from.t+dt,p,v,q:P.advance(from.q,P.spin(params),dt),distance:from.distance+P.length([from.v[0],0,from.v[2]])*dt};
 }
 function tick(target){
  while(!reason&&state.t+DT<=Math.min(target,4)+1e-12){
   if(grounded){
    state=rolling(state,DT);
    for(const [value,axis] of walls){
     const side=state.v[axis]>0?1:-1;
     if(axis===0?(state.p[0]-value)*side>=0:state.p[2]<=value){
      state.p[axis]=value-side*1e-6;state.v[axis]*=-.62;
      state.v[axis===0?2:0]*=.86;break;
     }
    }
    if(P.length(state.v)<.08){state.v=[0,0,0];reason='settled';}
    else if(state.t>=4-DT/2)reason='timeout';
    samples.push({...state,f:P.forces(state.v,state.q,params)});
    continue;
   }
   const next=P.step(state,DT,params),candidates=[];
   if(state.p[1]>P.R&&next.p[1]<=P.R)candidates.push({axis:1,value:P.R,positive:false,type:'ground'});
   for(const [value,axis] of walls)if(axis===0){
    if(state.p[0]<value&&next.p[0]>=value)candidates.push({axis,value,positive:true,type:'wall'});
    if(state.p[0]>value&&next.p[0]<=value)candidates.push({axis,value,positive:false,type:'wall'});
   }else if(state.p[2]>value&&next.p[2]<=value)candidates.push({axis,value,positive:false,type:'wall'});
   if(arrival===null&&state.p[2]>0&&next.p[2]<=0){const hit=event(DT,2,0,false);arrival=hit.t;contact=hit.p;}
   if(candidates.length){
    const hitTimes=candidates.map(c=>({c,s:event(DT,c.axis,c.value,c.positive)})).sort((a,b)=>a.s.t-b.s.t);
    const {c,s:hit}=hitTimes[0],remaining=DT-(hit.t-state.t);
    hit.p[c.axis]=c.value;
    if(c.type==='ground'){
     const impact=Math.abs(hit.v[1]);
     if(impact<.85){hit.v[1]=0;hit.v[0]*=.82;hit.v[2]*=.82;grounded=true;state=rolling(hit,remaining);}
     else{hit.v=[hit.v[0]*.84,-hit.v[1]*.48,hit.v[2]*.84];state=P.step(hit,remaining,params);}
    }else{
     hit.v[c.axis]*=-.62;
     const lateral=c.axis===0?2:0;hit.v[lateral]*=.86;
     state=P.step(hit,remaining,params);
     state.p[c.axis]=c.value+(state.v[c.axis]>0?1:-1)*1e-6;
    }
   }else state=next;
   if(arrival===null&&state.p[2]<=0){arrival=state.t;contact=state.p;}
   if(!reason&&state.t>=4-DT/2)reason='timeout';
   samples.push({...state,f:P.forces(state.v,state.q,params)});
  }
  return {samples,p:snapshot.params,angles:[snapshot.aim.yaw,snapshot.aim.pitch],dt:DT,end:samples[samples.length-1],arrival,contact,reason};
 }
 return {tick};
}
function run(snapshot){return runner(snapshot).tick(4);}
root.ThrowPhysics={pose,release,rotate,runner,run,DT};root.ThrowPhysics.workerSource='('+initializeThrow.toString()+')(self);';
})(typeof window==='undefined'?globalThis:window);
