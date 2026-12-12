// This module is embedded in the audited game coordinator. Only the same
// render objects used to draw the glove and hand supply contact socket poses.
function contactFrame(side, hand='glove'){
 const human=humanBodies[side];
 const node=hand==='bare'?human.visibleGrip:human.visiblePocket;
 const orientation=node.getWorldQuaternion(new T.Quaternion());
 return {node,orientation,position:wp(node),normal:
  hand==='bare'?human.barePalm.clone().applyQuaternion(orientation):
   new T.Vector3(0,0,-1).applyQuaternion(human.visualGlove.getWorldQuaternion(new T.Quaternion()))};
}

function finishVisiblePoseEvents(side){
 const a=actors[side], r=a.rig, action=a.action;
 const age=action?(sim-action.at)/1000:0;
 if(action?.kind==='extract'&&ball.owner===side&&ball.attachment==='glove'&&age>=.20){
  const bare=contactFrame(side,'bare'), glove=contactFrame(side);
  // Check the ball where the visible, moving glove carries it NOW.
  const center=carryInFrame(glove);
  const gap=bare.position.distanceTo(center);
  if(gap<=BallPhysics.R+.018){
   ball.attachment='bare';ball.p.copy(center);
   ball.caughtAt=sim;
   ball.heldOffset=center.sub(bare.position).applyQuaternion(bare.orientation.clone().invert());
   action.transferred=true;
   log('transfer',{side,gap,owner:ball.owner,authority:'visible-hand'});
  }
 }
 if(action?.kind==='extract'&&age>1.15&&ball.attachment==='glove'){
  a.action=null;readyAt=sim+1400;
  log('transfer-failed',{side,gap:contactFrame(side,'bare').position.distanceTo(ball.p)});
 }
 function fromPose(){
  return Object.fromEntries(Object.entries(r.bones).map(([k,b])=>[k,{q:b.quaternion.clone(),p:b.position.clone()}]));
 }
 if(action?.kind==='extract'&&ball.attachment==='bare'&&age>=.30&&
  (side!=='player'||(Math.abs(wrap(action.bodyYaw-bodyYaw))<.12&&(action.lowDelivery||a.low<.05)))){
  if(action.editOnly){
   if(sim-ball.caughtAt>=450){a.action=null;gripEditor.transferred()}
   return;
  }
  a.action={...action,kind:'delivery',at:sim,fromPose:fromPose()};
  log('delivery',{side,handGap:contactFrame(side,'bare').position.distanceTo(contactFrame(side).position)});
 }
 const phase=action?.kind==='delivery'?age/(action.duration||.85):0;
 if(action?.kind==='delivery'&&!action.released&&phase>=.52&&ball.owner===side&&ball.attachment==='bare'){
  action.released=true;
  const frame=contactFrame(side,'bare'),socket=frame.position;
  ball.p.copy(socket);ball.prev.copy(socket);
  // Legacy throw recipe is deliberately unchanged in this slice. Velocity,
  // orientation, and RPM are NOT yet derived from fingertip motion.
  ball.v.fromArray(action.snapshot.v);ball.w=[...action.snapshot.w];const edited=editedWorld(frame,action);
  ball.q=edited??[...action.snapshot.q];
  ball.recordGripStep=!!edited;
  if(edited)log('grip-release',{q:edited,hand:frame.orientation.toArray()});
  gripEditor.reset();
  ball.params={...action.snapshot.params};ball.owner=null;ball.phase='flight';
  ball.lastThrower=side;ball.releaseTick=ticks;ball.releasedAt=sim;
  stage=side==='player'?'throw':'receive';released=true;releaseAt=sim;throwPlan=null;
  log('release',{side,p:arr(socket),v:arr(ball.v),w:ball.w,q:ball.q,params:ball.params,
   authority:'visible-hand',socketError:ball.p.distanceTo(socket)});
  if(side==='player')tries++;else{total++;aiReturning=true}updateScore();
 }
 if(action?.kind==='delivery'&&age>=(action.duration||.85)){
  a.action={...action,kind:'recover',at:sim,
   recoverPocketLocal:r.root.worldToLocal(contactFrame(side).position),fromPose:fromPose()};
 }
 if(action?.kind==='recover'&&age>=.28)a.action=null;
}

function carryInFrame(frame){
 const keep=ball.heldOffset?1-smooth((sim-ball.caughtAt)/250):0;
 return keep ? frame.position.clone().addScaledVector(ball.heldOffset.clone().applyQuaternion(frame.orientation),keep)
             : frame.position.clone();
}

function syncVisibleStep(h){
 updateRig('player',h*4);updateRig('partner',h*4);
 poseHumans();
 finishVisiblePoseEvents('player');finishVisiblePoseEvents('partner');
}

// Sample before either actor moves. A fast ball may legitimately cross the
// opening in one 2 ms tick. Its end position cannot tell us where it entered.
function pocketStartDepth(side){
 const frame=contactFrame(side);
 return ball.p.clone().sub(frame.position).dot(frame.normal);
}

// A retreating glove can sweep its plane past a ball already inside the
// sphere. Reject the entire rear overlap, not just its first physics tick.
// A gap, a different release, or an intervening non-airborne tick ends it.
function allowsPocketEntry(actor,depth,distance,radius){
 const last=actor.rearOverlap;
 const continuing=last?.tick===ticks-1 && last.release===ball.releaseTick;
 // Only absorb round-off for a center exactly on the opening plane.
 if(distance<radius&&(depth < -1e-9 || continuing)){
  actor.rearOverlap={tick:ticks,release:ball.releaseTick};
  return false;
 }
 actor.rearOverlap=null;
 return true;
}
