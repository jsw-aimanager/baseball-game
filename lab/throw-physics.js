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
 const hand=pose(phase,aim),v=P.scale(hand.velocity,7*strength);if(v[2]>=-.1||P.length(v)<1)throw Error('앞으로 던질 속도가 없어 취소했습니다.');
 const omega=rotate(P.spin(p),aim),n=P.length(omega),params={...p,axis:n?Math.atan2(omega[1],omega[0])*180/Math.PI:0,gyro:n?Math.asin(clamp(omega[2]/n,-1,1))*180/Math.PI:0,speed:P.length(v)*3.6};
 const qAim=multiply([0,Math.sin(-aim.yaw/2),0,Math.cos(aim.yaw/2)],[Math.sin(aim.pitch/2),0,0,Math.cos(aim.pitch/2)]);
 return {releaseMs,stepMs,phase,strength,aim:{...aim},params,angularVelocity:omega,reference:{x:p.tx,y:p.ty},initial:{t:0,p:[...hand.hand],v,q:multiply(qAim,P.initial(p)),distance:0}};
}
function runner(snapshot){
 let state=JSON.parse(JSON.stringify(snapshot.initial)),samples=[{...state,f:P.forces(state.v,state.q,snapshot.params)}],reason=null;
 function event(h,coordinate,value){let lo=0,hi=h;for(let i=0;i<35;i++){const mid=(lo+hi)/2;if(P.step(state,mid,snapshot.params).p[coordinate]>value)lo=mid;else hi=mid;}return P.step(state,(lo+hi)/2,snapshot.params);}
 function tick(target){
  while(!reason&&state.t+DT<=Math.min(target,4)+1e-12){const next=P.step(state,DT,snapshot.params);let end=next;
   if(next.p[2]<=0){end=event(DT,2,0);reason='home';}
   if(next.p[1]<=P.R){const ground=event(DT,1,P.R);if(!reason||ground.t<end.t){end=ground;reason='ground';}}
   state=end;samples.push({...state,f:P.forces(state.v,state.q,snapshot.params)});if(state.t>=4-DT/2&&!reason)reason='timeout';
  }
  return {samples,p:snapshot.params,angles:[snapshot.aim.yaw,snapshot.aim.pitch],dt:DT,end:samples[samples.length-1],reason};
 }
 return {tick};
}
function run(snapshot){return runner(snapshot).tick(4);}
root.ThrowPhysics={pose,release,rotate,runner,run,DT};root.ThrowPhysics.workerSource='('+initializeThrow.toString()+')(self);';
})(typeof window==='undefined'?globalThis:window);
