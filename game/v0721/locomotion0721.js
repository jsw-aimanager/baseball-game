export function makeWalkFeet(T,walkSample,armProfiles){
 const clamp=T.MathUtils.clamp;
 const blend=T.MathUtils.lerp;
 const ease=t=>t*t*(3-2*t);
 const turn=(from,to)=>Math.atan2(Math.sin(to-from),Math.cos(to-from));
 const up=new T.Vector3(0,1,0);
 const gaitWeight=s=>clamp((s-2.6)/1.75,0,1);
 const clipSpeed=m=>m.run>.8?4.6:m.run>.32?3.2:2.4;

 // Source is in-place. Identify stance from the low backward-moving foot/ball
 // markers: Walk ~.56, Jog/Sprint ~.20–.24. The run uses a longer swing and
 // allows both feet off the ground, rather than accelerating a walk cycle.
 const timing=m=>({step:blend(.51,.86,m.run),duty:blend(.56,.24,m.run)});
 function geometry(f,scale){
  const {phase,pitch,yaw,anchor}=f;
  // The avatar's shoe is an ellipsoid with a local rear-heel/forefoot pivot.
  // Compensate vertical support so it rolls against y=0 instead of digging in.
  const pivot=phase==='heel'?.055:phase==='toe'?-.145:0;
  const normalY=Math.cos(pitch),normalZ=-Math.sin(pitch);
  const radius=Math.hypot(.0575*normalY,.145*normalZ);
  const groundY=(radius-.025*normalY+.05*normalZ)*scale;
  const z=pivot*(1-Math.cos(pitch))*scale;
  f.p.copy(anchor).add(new T.Vector3(0,0,z).applyAxisAngle(up,yaw));
  f.p.y=groundY+(f.lift||0);
 }
 function shoeSample(m,side,phase){
  const suffix=side.toLowerCase(),get=s=>walkSample(s+(side==='R'?.5:0),clipSpeed(m));
  const a=get(m.sourceDuty),b=get(.99999),s=get(phase);
  const foot=s['foot_'+suffix],ball=s['ball_'+suffix];
  const u=clamp((phase-m.sourceDuty)/(1-m.sourceDuty),0,1);
  const height=foot[1]-blend(a['foot_'+suffix][1],b['foot_'+suffix][1],u);
  const pitch=Math.atan2(ball[1]-foot[1],ball[2]-foot[2])+.53;
  return {height:clamp(height,0,.42),pitch:clamp(pitch,-.65,.52)};
 }

 // Anchor positions are only updated during swing or a measured settling step.
 function walkFeet(r,st,velocity,dt,time,allowed){
  const speed=velocity.length(),yaw=r.root.rotation.y,scale=r.root.scale.x;
  let m=st.motion;
  if(!allowed){
   if(m){for(const f of Object.values(st.feet)){
     f.swing=false;f.pitch=0;f.lift=0;f.p.y=.045;
   }delete st.motion;}
   return null;
  }
  if(speed<.055&&!m)return null;
  const ideal=(side,advance=0)=>{
   const direction=m.direction;
   return r.root.position.clone()
     .add(new T.Vector3(side==='L'?.13:-.13,0,-.05).applyAxisAngle(up,yaw).multiplyScalar(scale))
     .addScaledVector(direction,advance);
  };
  if(!m){
   m=st.motion={phase:.53,run:0,weight:0,sourceDuty:.56,dirReady:false,direction:new T.Vector3(0,0,-1).applyAxisAngle(up,yaw)};
   for(const side of ['L','R']){
    let f=st.feet[side];
    if(!f)f=st.feet[side]={p:ideal(side),yaw,from:new T.Vector3(),to:new T.Vector3()};
    f.anchor=f.p.clone();f.anchor.y=0;f.lift=0;f.pitch=0;f.swing=false;
   }
  }
  const moving=speed>.13;
  if(moving){
   const dir=velocity.clone().setY(0).normalize();
   if(!m.dirReady){m.direction.copy(dir);m.dirReady=true;}
   else m.direction.lerp(dir,1-Math.exp(-dt*14)).normalize();
  }
  m.run=blend(m.run,gaitWeight(speed),1-Math.exp(-dt*7));
  m.weight=blend(m.weight,clamp(speed/.75,0,1),1-Math.exp(-dt*10));
  m.sourceDuty=m.run>.32?.23:.56;
  const rearDirection=new T.Vector3(0,0,-1).applyAxisAngle(up,yaw);
  const lateralAxis=new T.Vector3(1,0,0).applyAxisAngle(up,yaw);
  const forward=m.direction.dot(rearDirection),lateral=m.direction.dot(lateralAxis);
  const shuffle=Math.abs(lateral)>.88&&m.run<.25;
  const leader=lateral>0?'L':'R';
  if(shuffle&&m.shuffleLead!==leader){m.shuffleNext=leader;for(const f of Object.values(st.feet))f.pending=false;}
  m.shuffleLead=shuffle?leader:null;
  const timingNow=timing(m),step=shuffle?.28:timingNow.step,duty=shuffle?.61:timingNow.duty,before=m.phase;
  if(moving)m.phase+=speed*dt/(2*step);
  const destination=(side,advance)=>{
   const goal=ideal(side,advance);
   if(!shuffle)return goal;
   const other=st.feet[side==='L'?'R':'L'].anchor,sign=side==='L'?1:-1;
   const separation=goal.clone().sub(other).dot(lateralAxis)*sign;
   return goal.addScaledVector(lateralAxis,sign*(clamp(separation,.16,.67)-separation));
  };
  for(const [side,f] of Object.entries(st.feet)){
   const offset=side==='R'?.5:0;
   const cycle=m.phase+offset,ph=cycle%1;
   const crossed=Math.floor(cycle-duty)>Math.floor(before+offset-duty);
   if(crossed&&!shuffle)f.pending=true;
   const rest=destination(side,0),drift=f.anchor.distanceTo(rest);
   const busy=Object.values(st.feet).some(o=>o!==f&&o.swing);
   const wantsStep=shuffle?side===m.shuffleNext&&!busy&&drift>(side===leader?.055:.038):
    !(m.run<.32&&busy)&&(f.pending||(!busy&&drift>.38));
   if(!f.swing&&((moving&&wantsStep)||(!moving&&!busy&&
      (drift>.075||Math.abs(turn(f.yaw,yaw))>.18)))){
    f.pending=false;f.swing=true;f.start=time;f.from.copy(f.anchor);f.fromYaw=f.yaw;
    f.fromPitch=f.pitch||0;
    f.duration=moving?(shuffle?clamp(264/Math.max(speed,.8),105,210):clamp((1-duty)*2*step/Math.max(speed,.9)*1000,170,470)):225;
    f.to.copy(moving?destination(side,clamp(speed*f.duration/1000+step*duty/2,0,step*.9)):rest);
    f.toYaw=yaw;f.settling=!moving;
   }
   if(f.swing){
    if(!moving&&!f.settling){
     f.settling=true;f.duration=Math.min(f.duration,time-f.start+175);
    }
    const u=clamp((time-f.start)/f.duration,0,1);
    // Redirect only the unplanted foot on a turn; the other anchor remains fixed.
    const goal=f.settling?rest:destination(side,clamp(speed*(1-u)*f.duration/1000+step*duty*.55,0,step*.9));
    if(u<.84)f.to.lerp(goal,1-Math.exp(-dt*(f.settling?14:9)));
    f.anchor.copy(f.from).lerp(f.to,ease(u));
    f.yaw=f.fromYaw+turn(f.fromYaw,f.toYaw)*ease(u);
    const sample=shoeSample(m,side,blend(m.sourceDuty,.99999,u));
    const envelope=Math.sin(Math.PI*u);
    f.lift=(f.settling?.048*envelope:Math.max(.040*envelope,sample.height*(shuffle?.22:blend(.41,.35,m.run))*envelope));
    const groundPitch=f.settling?0:.22*Math.max(.2,forward);
    f.pitch=blend(f.fromPitch,groundPitch,ease(u))+sample.pitch*envelope*.58*Math.max(.2,forward);
    f.phase='swing';
    if(u>=1){f.swing=false;f.phase='heel';f.landed=time;f.pitch=groundPitch;f.lift=0;if(shuffle)m.shuffleNext=side==='L'?'R':'L';}
   }else{
    const since=time-(f.landed??-1e5);
    const heel=moving?1-ease(clamp(since/90,0,1)):0;
    const push=moving&&ph<duty&&since>95?ease(clamp((ph/duty-.58)/.42,0,1)):0;
    f.phase=heel>.01?'heel':push>.01?'toe':'flat';
    const wanted=(heel*.22-push*blend(.34,.48,m.run))*Math.max(.2,forward);
    f.pitch=blend(f.pitch||0,wanted,1-Math.exp(-dt*26));f.lift=0;
   }
   geometry(f,scale);
  }
  const sample=walkSample(m.phase,clipSpeed(m));
  const hips=r.bones.hips;
  const support=Object.values(st.feet).filter(f=>!f.swing);
  const hipYaw=(sample.thigh_l[2]-sample.thigh_r[2])*.55;
  hips.position.y+=((sample.pelvis[1]-.89)*.41-.052)*m.weight;
  const stanceOffset=shuffle&&support.length===1?
   clamp(support[0].anchor.clone().sub(r.root.position).dot(lateralAxis),-.12,.12)*.40:0;
  hips.position.x=(sample.pelvis[0]*(shuffle?.19:.46)+stanceOffset)*m.weight;
  hips.rotation.y+=hipYaw*m.weight;
  hips.rotation.z-=sample.pelvis[0]*.78*m.weight;
  hips.rotation.x-=m.run*.10*m.weight;
  if(!support.length&&m.run>.4)hips.position.y+=.025*m.run;
  r.root.updateMatrixWorld(true);
  const armAt=name=>{
   const clip=armProfiles[name],f=(m.phase%1)*(clip.length-1),i=Math.floor(f);
   return blend(clip[i],clip[i+1],f-i);
  };
  const jog=blend(armAt('Walk_Loop'),armAt('Jog_Fwd_Loop'),clamp(m.run*2,0,1));
  const freeArm=blend(jog,armAt('Sprint_Loop'),clamp(m.run*2-1,0,1));
  return {sample,weight:m.weight,hipYaw,phase:m.phase,run:m.run,freeArm};
 }
 return walkFeet;
}
