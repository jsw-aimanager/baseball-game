/* Experimental seam-response model v4. SI units, world x right/y up/z toward rubber. */
(function initialize(root){
  'use strict';
  const R=0.0366, MASS=0.145, RHO=1.225, AREA=Math.PI*R*R;
  const add=(a,b)=>a.map((x,i)=>x+b[i]);
  const scale=(a,k)=>a.map(x=>x*k);
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
  const length=a=>Math.hypot(...a);
  const unit=a=>length(a)>1e-12?scale(a,1/length(a)):[0,0,0];
  const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const radians=d=>d*Math.PI/180;
  function multiply(a,b){return [a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-dot(a.slice(0,3),b.slice(0,3))];}
  function rotation(axis,angle){return [...scale(unit(axis),Math.sin(angle/2)),Math.cos(angle/2)];}
  function rotate(q,v){const t=scale(cross(q.slice(0,3),v),2);return add(v,add(scale(t,q[3]),cross(q.slice(0,3),t)));}
  // Four tangent semicircles on the insphere of a sphericon.
  // Mathematical cover approximation, not a scan of a manufactured ball.
  function seamPoint(t){
    const wrapped=((t%(2*Math.PI))+2*Math.PI)%(2*Math.PI);
    const segment=Math.floor(wrapped/(Math.PI/2));
    const u=(wrapped-segment*Math.PI/2)*2;
    const c=Math.cos(u),s=Math.sin(u);
    const pieces=[[c,1,s],[-1,c,-s],[-c,-1,s],[1,-c,-s]];
    return scale(pieces[segment],Math.SQRT1_2);
  }
  // Arc-length quadrature of the same procedural seam used by the renderer.
  const seamSamples=Array.from({length:96},(_,i)=>{
    const t=(i+.5)*2*Math.PI/96, n=seamPoint(t);
    return {n,weight:length(add(seamPoint(t+.001),scale(seamPoint(t-.001),-1)))/.002};
  });
  const totalWeight=seamSamples.reduce((s,n)=>s+n.weight,0);
  const olb3Samples=Array.isArray(root.OLB3ForceSamples)?root.OLB3ForceSamples:null;
  function spin(p){const a=radians(p.axis),g=radians(p.gyro);return scale([Math.cos(a)*Math.cos(g),Math.sin(a)*Math.cos(g),Math.sin(g)],p.rpm*2*Math.PI/60);}
  function initial(p){const preset=rotation([0,1,0],p.preset==='four'?Math.PI/2:0);const axis=length(spin(p))>0?unit(spin(p)):[1,0,0];return multiply(rotation(axis,radians(p.phase)),preset);}
  function advance(q,omega,dt){return unitQuaternion(multiply(rotation(omega,length(omega)*dt),q));}
  function unitQuaternion(q){const n=length(q);return scale(q,1/n);}
  function orientation(p,t){return advance(initial(p),spin(p),t);}
  function forces(v,q,p){
    const speed=length(v), direction=unit(v), pressure=.5*RHO*AREA*speed*speed;
    const drag=scale(direction,-pressure*p.drag);
    const omega=spin(p), transverse=cross(omega,v), omegaLength=length(omega);
    const efficiency=speed*omegaLength>0?length(transverse)/(speed*omegaLength):0;
    const liftCoefficient=Math.min(.35,1.1*R*omegaLength/Math.max(speed,1e-9))*efficiency;
    const magnus=scale(unit(transverse),pressure*liftCoefficient);
    let response=[0,0,0];
    const experiment=p.seamExperiment===true;
    const heightFactor=experiment?p.seamHeightMm/.7874:1;
    const samples=experiment?olb3Samples:seamSamples;
    if(p.seamOn&&heightFactor!==0){
      if(!samples)throw Error('OLB3 실밥 표본이 없어 돌출 공력 실험을 실행할 수 없습니다.');
      const localDirection=rotate([-q[0],-q[1],-q[2],q[3]],direction);
      let x=0,y=0,z=0;
      for(const sample of samples){
        const n=experiment?sample:sample.n,alignment=dot(n,localDirection);
        const weight=experiment?Math.exp(-Math.pow((alignment-.2)/.25,2))/samples.length:Math.exp(-Math.pow((alignment-.2)/.25,2))*sample.weight/totalWeight;
        x+=(n[0]-alignment*localDirection[0])*weight;
        y+=(n[1]-alignment*localDirection[1])*weight;
        z+=(n[2]-alignment*localDirection[2])*weight;
      }
      response=rotate(q,[x,y,z]);
    }
    const seam=scale(response,pressure*p.seam*4*heightFactor);
    const gravity=[0,-MASS*(p.gravity===undefined?9.80665:p.gravity),0];
    return {drag,magnus,seam,gravity,total:add(gravity,add(drag,add(magnus,seam)))};
  }
  function validate(p){
    const ranges={speed:[38,189],rpm:[0,5500],axis:[-180,180],gyro:[-90,90],phase:[0,360],rx:[-2,2],ry:[.5,3],extension:[0,3],tx:[-4,4],ty:[-1,5],drag:[0,.7],seam:[0,.2]};
    for(const [key,[min,max]] of Object.entries(ranges))if(!Number.isFinite(p[key])||p[key]<min||p[key]>max)throw Error('입력 범위 오류 · '+key);
    if(typeof p.seamOn!=='boolean')throw Error('실밥 ON/OFF 입력 오류');
    if(p.seamExperiment!==undefined&&typeof p.seamExperiment!=='boolean')throw Error('돌출 공력 실험 입력 오류');
    if(p.seamExperiment&&(!Number.isFinite(p.seamHeightMm)||p.seamHeightMm<0||p.seamHeightMm>2))throw Error('실밥 돌출 높이는 0~2mm 범위입니다.');
    if(p.seamExperiment&&!olb3Samples)throw Error('OLB3 실밥 표본이 없어 돌출 공력 실험을 실행할 수 없습니다.');
    if(p.gravity!==undefined&&(!Number.isFinite(p.gravity)||p.gravity<0||p.gravity>20))throw Error('중력 입력 오류');
    if(!['four','two'].includes(p.preset))throw Error('실밥 프리셋 오류');
  }
  function acceleration(v,q,p){return scale(forces(v,q,p).total,1/MASS);}
  function step(state,h,p){
    const omega=spin(p),qMid=advance(state.q,omega,h/2),qEnd=advance(state.q,omega,h);
    const a1=acceleration(state.v,state.q,p);
    const v2=add(state.v,scale(a1,h/2)),a2=acceleration(v2,qMid,p);
    const v3=add(state.v,scale(a2,h/2)),a3=acceleration(v3,qMid,p);
    const v4=add(state.v,scale(a3,h)),a4=acceleration(v4,qEnd,p);
    const weighted=(a,b,c,d)=>a.map((n,i)=>(n+2*b[i]+2*c[i]+d[i])/6);
    return {t:state.t+h,p:add(state.p,scale(weighted(state.v,v2,v3,v4),h)),v:add(state.v,scale(weighted(a1,a2,a3,a4),h)),q:qEnd,distance:state.distance+h*(length(state.v)+2*length(v2)+2*length(v3)+length(v4))/6};
  }
  function sample(state,p){return {...state,f:forces(state.v,state.q,p)};}
  function crossing(state,h,p,plane){
    let lo=0,hi=h;
    for(let i=0;i<38;i++){
      const mid=(lo+hi)/2;
      if(step(state,mid,p).p[2]>plane)lo=mid;else hi=mid;
    }
    return step(state,(lo+hi)/2,p);
  }
  function solveAim(p,start,target,guess,offset=[0,0]){
    if(!Array.isArray(start.position)||!Array.isArray(start.velocity)||!Array.isArray(target)||!Array.isArray(guess)||!Array.isArray(offset)||
       start.position.length!==3||start.velocity.length!==3||target.length!==3||guess.length!==2||offset.length!==2||
       ![...start.position,...start.velocity,...target,...guess,...offset].every(Number.isFinite)||start.position[2]<=target[2])throw Error('조준 궤적 입력 오류');
    const speed=length(start.velocity),q=start.q||initial(p),h=.004;
    function at(angles){
      let state={t:0,p:[...start.position],v:[speed*Math.sin(angles[0])*Math.cos(angles[1]),speed*Math.sin(angles[1]),-speed*Math.cos(angles[0])*Math.cos(angles[1])],q:[...q],distance:0};
      for(let i=0;i<Math.ceil(4/h);i++){
        const next=step(state,h,p);
        if(next.p[2]<=target[2]){
          const fraction=Math.max(0,Math.min(1,(state.p[2]-target[2])/(state.p[2]-next.p[2])));
          return step(state,h*fraction,p).p;
        }
        state=next;
      }
      return null;
    }
    const clampAngle=x=>Math.max(-1.25,Math.min(1.25,x));
    let angles=[guess[0]-offset[0],guess[1]-offset[1]],best=[...angles],bestError=Infinity;
    let end=at(angles);
    if(!end){
      for(const delta of [.12,-.12,.24,-.24,.4,-.4]){
        const candidate=[angles[0],clampAngle(angles[1]+delta)],point=at(candidate);
        if(point){angles=candidate;end=point;break}
      }
    }
    for(let i=0;i<10&&end;i++){
      const error=[end[0]-target[0],end[1]-target[1]],magnitude=Math.hypot(...error);
      if(magnitude<bestError){bestError=magnitude;best=[...angles]}
      if(magnitude<.01)return [angles[0]+offset[0],angles[1]+offset[1]];
      const epsilon=.001,horizontal=at([angles[0]+epsilon,angles[1]]),vertical=at([angles[0],angles[1]+epsilon]);
      if(!horizontal||!vertical)break;
      const a=(horizontal[0]-end[0])/epsilon,b=(vertical[0]-end[0])/epsilon,c=(horizontal[1]-end[1])/epsilon,d=(vertical[1]-end[1])/epsilon,det=a*d-b*c;
      if(Math.abs(det)<1e-8)break;
      let dyaw=(d*error[0]-b*error[1])/det,dpitch=(-c*error[0]+a*error[1])/det;
      const step=Math.max(1,Math.abs(dyaw)/.12,Math.abs(dpitch)/.12);
      dyaw/=step;dpitch/=step;
      let improved=false;
      for(const scale of [1,.5,.25,.125]){
        const candidate=[clampAngle(angles[0]-dyaw*scale),clampAngle(angles[1]-dpitch*scale)],point=at(candidate);
        if(!point)continue;
        const candidateError=Math.hypot(point[0]-target[0],point[1]-target[1]);
        if(candidateError<magnitude){angles=candidate;end=point;improved=true;break}
      }
      if(!improved)break;
    }
    return [best[0]+offset[0],best[1]+offset[1]];
  }
  function simulate(p,angles,dt=.00025,allowGround=false,endZ=0,initialState=null,homeZ=0){
    validate(p);
    if(!Number.isFinite(endZ)||endZ>0||endZ< -12)throw Error('관찰 종료면 범위 오류');
    if(!Number.isFinite(homeZ)||homeZ< -4||homeZ>4)throw Error('목표 깊이 범위 오류');
    if(!Number.isFinite(dt)||dt<=0||dt>.01)throw Error('적분 간격 오류');
    if(!Array.isArray(angles)||angles.length!==2||angles.some(a=>!Number.isFinite(a)||Math.abs(a)>1.3))throw Error('발사각 범위 초과');
    const [yaw,pitch]=angles,speed=p.speed/3.6;
    let state={t:0,p:[p.rx,p.ry,18.44-p.extension],v:[speed*Math.sin(yaw)*Math.cos(pitch),speed*Math.sin(pitch),-speed*Math.cos(yaw)*Math.cos(pitch)],q:initial(p),distance:0};
    if(initialState){
      if(!Array.isArray(initialState.position)||!Array.isArray(initialState.velocity)||initialState.position.length!==3||initialState.velocity.length!==3||![...initialState.position,...initialState.velocity].every(Number.isFinite)||initialState.position[2]<=0||initialState.velocity[2]>=0||
         initialState.q!==undefined&&(!Array.isArray(initialState.q)||initialState.q.length!==4||!initialState.q.every(Number.isFinite)||length(initialState.q)<1e-12))throw Error('초기 상태 입력 오류');
      state.p=[...initialState.position];state.v=[...initialState.velocity];
      if(initialState.q)state.q=unitQuaternion([...initialState.q]);
    }
    const samples=[sample(state,p)];let home=null;
    for(let i=0;i<Math.ceil(4/dt);i++){
      const h=Math.min(dt,4-state.t);
      const next=step(state,h,p);
      if(![...next.p,...next.v,next.distance].every(Number.isFinite))throw Error('비행 계산 실패');
      if(!home&&next.p[2]<=homeZ)home=sample(crossing(state,h,p,homeZ),p);
      if(next.p[2]<=endZ){
        const event=crossing(state,h,p,endZ);
        if(!allowGround&&event.p[1]<R)throw Error('목표면 도달 전 지면 접촉');
        const end=sample(event,p);samples.push(end);
        return {samples,p:{...p},angles:[...angles],dt,end,home:home||end};
      }
      if(!allowGround&&next.p[1]<R)throw Error('목표면 도달 전 지면 접촉');
      state=next;samples.push(sample(state,p));
    }
    throw Error('4초 이내 목표면에 도달하지 못했습니다.');
  }
  function homeFlight(view){
    const end=view.home;
    return {...view,samples:[...view.samples.filter(s=>s.t<end.t),end],end};
  }
  function solve(p){
    validate(p);const distance=18.44-p.extension;
    let angles=[Math.atan2(p.tx-p.rx,distance),Math.atan2(p.ty-p.ry,distance)];
    for(let i=0;i<12;i++){
      const end=simulate(p,angles,.0005,true).end.p,error=[end[0]-p.tx,end[1]-p.ty];
      if(Math.hypot(...error)<.00001){const flight=simulate(p,angles);if(Math.hypot(flight.end.p[0]-p.tx,flight.end.p[1]-p.ty)<.001)return angles;}
      const epsilon=.0001;
      const horizontal=simulate(p,[angles[0]+epsilon,angles[1]],.0005,true).end.p;
      const vertical=simulate(p,[angles[0],angles[1]+epsilon],.0005,true).end.p;
      const a=(horizontal[0]-end[0])/epsilon,b=(vertical[0]-end[0])/epsilon,c=(horizontal[1]-end[1])/epsilon,d=(vertical[1]-end[1])/epsilon,det=a*d-b*c;
      if(Math.abs(det)<1e-8)break;
      angles=[angles[0]-(d*error[0]-b*error[1])/det,angles[1]-(-c*error[0]+a*error[1])/det];
    }
    throw Error('목표점 계산이 수렴하지 않았습니다.');
  }
  function at(flight,t){
    if(!Number.isFinite(t))throw Error('재생 시각 입력 오류');
    const samples=flight.samples,clamped=Math.max(0,Math.min(t,flight.end.t));
    let lo=0,hi=samples.length-1;
    while(lo+1<hi){const mid=(lo+hi)>>1;if(samples[mid].t<clamped)lo=mid;else hi=mid;}
    const a=samples[lo],b=samples[hi];
    const state=Math.abs(clamped-b.t)<1e-13?b:Math.abs(clamped-a.t)<1e-13?a:step(a,clamped-a.t,flight.p);
    return sample(state,flight.p);
  }

  function meanSeam(flight){let sum=[0,0,0];const s=flight.samples;for(let i=1;i<s.length;i++)sum=add(sum,scale(add(s[i-1].f.seam,s[i].f.seam),(s[i].t-s[i-1].t)/2));return scale(sum,1/flight.end.t);}
  function referenceLift(){
    const observed={two:[.05,.07,.17,.18],four:[.15,.16,.17,.21]},rows=[];
    const speed=34.9,pressure=.5*RHO*AREA*speed*speed;
    for(const [i,S] of [.05,.10,.15,.20].entries())for(const preset of ['two','four']){
      const p={rpm:S*speed/R*60/(2*Math.PI),axis:0,gyro:0,phase:0,preset,drag:.35,seam:.08,seamOn:true};
      let sum=0;
      for(let j=0;j<256;j++){const t=(j+.5)/256*60/p.rpm,f=forces([0,0,-speed],orientation(p,t),p);sum+=(f.magnus[1]+f.seam[1])/pressure/256;}
      rows.push({S,preset,observed:observed[preset][i],predicted:sum,error:sum-observed[preset][i]});
    }
    const absolute=rows.reduce((s,r)=>s+Math.abs(r.error),0),referenceTotal=rows.reduce((s,r)=>s+Math.abs(r.observed),0);
    return {rows,mae:absolute/rows.length,normalizedAgreement:100*Math.max(0,1-absolute/referenceTotal)};
  }
  root.BallPhysics={R,MASS,seamPoint,seamSamples,rotate,orientation,spin,initial,advance,forces,validate,simulate,solve,solveAim,at,meanSeam,step,homeFlight,referenceLift,length,add,scale,cross,dot,unit};
  root.BallPhysics.workerSource=(olb3Samples?'self.OLB3ForceSamples='+JSON.stringify(olb3Samples)+';':'')+'('+initialize.toString()+')(self);';
})(typeof window==='undefined'?globalThis:window);
