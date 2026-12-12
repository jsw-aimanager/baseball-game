
 const targetV=new T.Vector3(),root=partner.root.position;
 const toBall=ball.p.clone().sub(root).setY(0);
 const turn=(face,rate)=>{
   if(face.lengthSq()>.000001)aiYaw+=T.MathUtils.clamp(wrap(Math.atan2(-face.x,-face.z)-aiYaw),-h*rate,h*rate);
 };
 const loose=ball.phase==='rest'||ball.phase==='rolling';
 const slow=loose&&ball.v.length()<1.6;
 const fielding=flightToAI&&!slow&&eta>0;
 const pursue=!reserve&&ad/2.4+.25<pd/2.4;
 const actor=actors.partner;
 // Open a lane beside the ball before pivoting. Keep the step direction
 // fixed while the ball passes the centreline between the feet.
 if(!pursue||!slow||(ad>=.39&&aiVel.length()<.025))actor.clearStep=null;
 let crossReach=0;
 if(fielding){
  actors.partner.plantedAt=0;
  // Short lateral shuffle while receiving. Face the incoming throw.
  if(mayChase){
   turn(ball.v.clone().setY(0).negate(),2.8);
   targetV.copy(chasePoint).sub(root).setY(0);
   // On the throwing-arm side the glove shoulder also has to cross
   // the torso. Bring that shoulder behind the incoming line.
   const across=new T.Vector3(-Math.cos(aiYaw),0,Math.sin(aiYaw));
   crossReach=T.MathUtils.clamp((targetV.dot(across)-.1)/.25,0,1);
   targetV.addScaledVector(across,.17*crossReach);
   if(targetV.length()>.10)targetV.setLength(Math.min(2.2,targetV.length()*7));
   else targetV.set(0,0,0);
  }
 }else if(pursue){
  const hand=aiPicking?aiPickHand:ball.phase==='rest'?'bare':'glove';
  const offset=hand==='bare'?-.12:.02;
  if(slow&&ad<.36&&!aiPicking&&!actor.clearStep){
   const side=new T.Vector3(Math.cos(aiYaw),0,-Math.sin(aiYaw));
   actor.clearStep=side.multiplyScalar(side.dot(toBall)>0?-1:1);
  }
  if(actor.clearStep){
   if(ad<.39)targetV.copy(actor.clearStep).multiplyScalar(Math.min(.75,(.46-ad)*5));
   actor.plantedAt=0;
  }else{
   if(ad>.001){
    const bearing=Math.atan2(-toBall.x,-toBall.z);
    const desired=bearing+Math.atan2(offset,.42);
    aiYaw+=T.MathUtils.clamp(wrap(desired-aiYaw),-h*4.2,h*4.2);
   }
   const fwd=new T.Vector3(-Math.sin(aiYaw),0,-Math.cos(aiYaw));
   const stance=new T.Vector3(offset,0,-.42).applyAxisAngle(new T.Vector3(0,1,0),aiYaw);
   const delta=toBall.clone().sub(stance);
   const error=delta.length(),ahead=fwd.dot(toBall);
   const aligned=ahead>.24&&ahead/ad>.78;
   const near=slow&&aligned&&error<(aiPicking?.32:.12);
   // Wait for the visible body's last step on dead balls.
   const planted=ball.phase!=='rest'||humanBodies.partner.feetDown();
   if(near&&planted&&aiVel.length()<(aiPicking?.65:.28)){
    if(!actors.partner.plantedAt)actors.partner.plantedAt=sim;
    wantsAIPick=!!aiPicking||sim-actors.partner.plantedAt>=112;
   }else actors.partner.plantedAt=0;
   const canStep=ahead/ad>.78;
   if(canStep&&error>.025&&(!wantsAIPick||error>.11)){
    targetV.copy(delta).setLength(Math.min(wantsAIPick?.48:ad<.74?.85:2.6,error*4.8));
   }
   if(slow&&targetV.dot(fwd)<0)targetV.addScaledVector(fwd,-targetV.dot(fwd));
  }
 }
 aiVel.lerp(targetV,1-Math.exp(-h*(fielding?7+5*crossReach:14)));
 // End the braking tail once planted at a stationary ball.
 // A moving roller still needs a live adjustment step.
 if(wantsAIPick && ball.phase==='rest' && targetV.lengthSq()===0)aiVel.set(0,0,0);
 root.addScaledVector(aiVel,h);
