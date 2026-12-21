// Adapt only the person at the controls. Q's visible skeleton faces -Z
// without the X reflection that H29 already applies to its catcher.
export function handed(code,pen){
 const swap=(old,next)=>{
   if(!code.includes(old))throw Error('투구 손 연결 실패 · '+old.slice(0,42))
   code=code.replace(old,next)
 }
 swap('function syncVisibleStep(h){',`
 function swapped(side){
   return ${pen?"bridge.left && (mound16 ? side==='partner' : side==='player')":"!bridge.left && side==='player'"}
 }
 function localSide(v,point=true){
   if(!swapped('player'))return v.clone()
   const root=player.root,x=new T.Vector3(1,0,0).applyQuaternion(root.quaternion)
   return v.clone().addScaledVector(x,-2*(v.dot(x)-(point?root.position.dot(x):0)))
 }
 function lateral(side,v){return swapped(side)?[v[0],-v[1],-v[2],...v.slice(3)]:v}
 function syncVisibleStep(h){
   const skin=humanBodies.player.root
   // Restore the native solver basis before reading last frame's rig.
   if(swapped('player')){skin.scale.x=${pen?-1:1};skin.updateMatrixWorld(true)}
 `)
 swap('poseHumans();\n finishVisiblePoseEvents',`poseHumans();
 if(swapped('player')){skin.scale.x=${pen?1:-1};skin.updateMatrixWorld(true)}
 finishVisiblePoseEvents`)
 // External points are in world space, authored offsets stay in rig space.
 swap('target=V(a.reflex.goal);','target=side==="player"?localSide(V(a.reflex.goal)):V(a.reflex.goal);')
 swap("target=ball.p.clone().setY(Math.max(.075", "target=(side==='player'?localSide(ball.p):ball.p.clone()).setY(Math.max(.075")
 swap('fieldGoal:a.fieldGoal,','fieldGoal:side==="player"&&a.fieldGoal?{...a.fieldGoal,position:localSide(a.fieldGoal.position)}:a.fieldGoal,')
 swap('a.holdFrom.clone().lerp(target','(side==="player"?localSide(a.holdFrom):a.holdFrom.clone()).lerp(target')
 swap('target.addScaledVector(a.recoil.dir,','target.addScaledVector(side==="player"?localSide(a.recoil.dir,false):a.recoil.dir,')
 swap('Math.sin(-yaw)*.25','Math.sin(-yaw)*.25*(swapped(side)?-1:1)')
 swap("a.armTarget=a.armTarget||wp(",`if(swapped(side)&&!action&&(a.reflex||trying||ball.owner!==side))normal=localSide(normal,false);
 a.armTarget=a.armTarget||wp(`)
 swap('baseQ=BallPhysics.initial(p),baseW=BallPhysics.spin(p)','baseQ=lateral(side,BallPhysics.initial(p)),baseW=lateral(side,BallPhysics.spin(p))')
 swap('ball.lastThrower=side;',`bridge.release={side,time:sim,position:arr(ball.p),velocity:arr(ball.v),spin:[...ball.w],gap:socket.distanceTo(ball.p)};
 ball.lastThrower=side;`)
 if(pen){
   // H29 receiving hand only. All targets below use the authored right-handed
   // rig frame. Reflect the solved player once, as in syncVisibleStep.
   swap('  humanBodies[side].pose({',`
  let restoreExchange;
  if(side==='player'&&!mound16&&action&&!action.editOnly){
   const taking=action.kind==='extract';
   const root=a.rig.root;
   const world=(x,y,z)=>new T.Vector3(x,y,z).applyQuaternion(root.quaternion).add(root.position);
   const local=v=>v.clone().applyQuaternion(root.quaternion.clone().invert());
   if(taking&&ball.attachment==='glove'&&!action.exchange){
    const cf=contactFrame('player');
    action.exchange={start:local(cf.position.clone().sub(root.position)),face:local(cf.normal),
      grip:local(wp(humanBodies.player.visibleGrip).sub(root.position))};
   }
   const ex=action.exchange;
   if(ex&&(taking||action.kind==='delivery'&&phase<.34)){
    const height=(a.low||0)*.18;
    const approach=taking?smooth(elapsed/.146):1;
    const retract=taking?action.transferred?smooth((sim-ball.caughtAt)/110):0:1;
    const finish=taking?0:smooth((phase-.16)/.18);
    const point=world(...ex.start.toArray()).lerp(world(-.064-.28*retract,1.15-height-.26*retract,-.548-.04*retract),approach);
    const facing=new T.Vector3(.86,-.16,.63).normalize().applyQuaternion(root.quaternion);
    const start=ex.face.clone().applyQuaternion(root.quaternion);
    const normal=start.clone().applyQuaternion(new T.Quaternion().slerp(new T.Quaternion().setFromUnitVectors(start,facing),approach));
    const rest=new T.Vector3(0,0,-1).transformDirection(a.rig.glove.matrixWorld);
    normal.applyQuaternion(new T.Quaternion().slerp(new T.Quaternion().setFromUnitVectors(normal,rest),finish));
    a.rig.recv9={point:point.lerp(wp(a.rig.pocket),finish),normal};
    // In the unreflected solver, -Z is the palm normal and -Y points
    // down the fingers. Rotate the throwing palm into the open mitt.
    const weight=taking?smooth(elapsed/.132):1-smooth(elapsed/.102);
    if(weight>0){
     const hand=a.rig.bones.Rhand,q=hand.quaternion.clone();
     const z=new T.Vector3(-.86,-.16,.63).normalize();
     const y=new T.Vector3(-.26,.85,.47);
     const x=y.clone().cross(z).normalize();
     y.crossVectors(z,x);
     // Oppose the glove with the fingers outside the leather rim.
     const back=z.clone().negate();
     const heel=new T.Vector3(Math.sin(1.28),-Math.cos(1.28),0);
     const span=heel.clone().cross(back).normalize();heel.crossVectors(back,span);
     const plane=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(span,heel,back));
     const bevel=plane.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(-.691,.368,.104,'ZYX'))).multiply(plane.invert());
     const target=hand.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(root.quaternion).multiply(bevel).multiply(new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z)));
     hand.quaternion.slerp(target,weight);hand.updateMatrixWorld(true);
     restoreExchange=()=>{hand.quaternion.copy(q);hand.updateMatrixWorld(true)};
    }
    if(taking){
     a.rig.passing=true;
     // Reach the open side first, then approach the pocket along its normal.
     const guide=new T.Vector3(-.0026,.0042,-.0128);
     const matrix=humanBodies.player.visualGlove.matrixWorld;
     guide.applyMatrix4(matrix).sub(new T.Vector3().setFromMatrixPosition(matrix));
     const clear=.32*retract+.139*(1-smooth((elapsed-.114)/.083));
     rightGoal=world(...ex.grip.toArray()).lerp(point.clone().add(guide).addScaledVector(facing,clear),smooth(elapsed/.134));
    }else if(elapsed<.096&&rightGoal&&a.rig.lastGrip5){
     ex.depart??=local(a.rig.lastGrip5.clone().sub(root.position));
     rightGoal=world(...ex.depart.toArray()).lerp(rightGoal,smooth(elapsed/.096));
    }
   }
  }
  humanBodies[side].pose({`)
   swap("fold7(ball.owner==='player'&&ball.attachment==='glove'?1:", "fold7(actors.player.action?.exchange&&actors.player.action.kind==='extract'?.08:ball.owner==='player'&&ball.attachment==='glove'?1:")
   swap("cuff.position.set(0,.069,.052)", "cuff.position.set(0,.074,.058)")

   swap("headPitch:side==='player'?-cameraLook:0\n  });", "headPitch:side==='player'?-cameraLook:0\n  });restoreExchange?.();")

   // Preserve a continuous centre at transfer. Take up slack while the
   // fingers close, then retain the original final grip and release timing.
   swap('const keep=ball.heldOffset?1-smooth((sim-ball.caughtAt)/250):0;',`
    const exchange=ball.owner==='player'&&ball.attachment==='bare'&&actors.player.action?.exchange;
    const slack=exchange?1-.84*smooth((sim-ball.caughtAt)/26):1;
    const keep=ball.heldOffset?slack*(1-smooth((sim-ball.caughtAt)/250)):0;`)

   // Make room on the glove side of the gather. Solve the elbow and wrist
   // against the displaced glove instead of shifting a solved wrist.
   swap('const target28=()=>gloveGoal.clone().sub(glove.position.clone().applyQuaternion(q));',`
    const separate=get?.5*ease(age,.02,.15)+.5*ease(age,.20,.29):pitch?1-S(.245,.318):0;
    const clearance=v(0,-.045,.075).multiplyScalar(separate);
    if(get)clearance.y-=.025*pulse(age,.055,.154,.17,.211);
    const target28=()=>gloveGoal.clone().add(clearance.clone().sub(glove.position).applyQuaternion(q));
`)
   // Allow the receiving elbow to travel back down from the wind-up.
   // Both the iterative wrist constraint and the final arm use the same
   // pole hemisphere and the native angular speed limit.
   swap('b.name!=="RightArm"&&b.pole&&pole.dot(b.pole)<0','b.name!=="RightArm"&&!b.receiving&&b.pole&&pole.dot(b.pole)<0')
   swap('const pole28=()=>', 'arm.receiving=!!read&&!get&&!pitch; const pole28=()=>')
   swap('solve(shoulder,{pole:arm.pole},target28()', 'solve(shoulder,{pole:arm.pole,receiving:arm.receiving},target28()')
   // Keep the wrist constraint active through follow-through and ready pose.
   swap('const poseWeight28=pitch?1-S(.82,.99):get?1:closed28;', 'const poseWeight28=1;')
   swap('for(let pass=0;pass<5;pass++){','for(let pass=0;pass<9;pass++){')

   swap("mound16=role16.value==='pitch';","mound16=role16.value==='pitch';partner.frame.scale.x=swapped('partner')?-1:1;partner.frame.updateWorldMatrix(true,true);")
   swap('new T.Vector3(t.x-o.right*.01,','new T.Vector3((swapped("partner")?-1:1)*(t.x-o.right*.01),')
   swap('const a=.039-shot16.yaw','const a=(swapped("partner")?-.039:.039)-shot16.yaw')
   swap("Math.sin(yaw)*.64","Math.sin(yaw)*.64*(swapped(side)?-1:1)")
   swap('const point=give.start.clone().addScaledVector(give.dir,','const point=localSide(give.start).addScaledVector(localSide(give.dir,false),')
   swap('const normal=give.face.clone();','const normal=localSide(give.face,false);')
   swap('point:a.armTarget,normal:viewDirection()', 'point:a.armTarget,normal:localSide(viewDirection(),false)')
   code=code.replaceAll('of [dx,-dy].entries()', "of [swapped('player')?-dx:dx,-dy].entries()")
 }
 return code
}

