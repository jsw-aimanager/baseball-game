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
   // Make room on the glove side of the gather. Solve the elbow and wrist
   // against the displaced glove instead of shifting a solved wrist.
   swap('const target28=()=>gloveGoal.clone().sub(glove.position.clone().applyQuaternion(q));',`
    const separate=get?.5*ease(age,.02,.15)+.5*ease(age,.20,.29):pitch?1-S(.245,.318):0;
    const clearance=v(0,-.045,.075).multiplyScalar(separate);
    if(get)clearance.y-=.025*pulse(age,.055,.154,.17,.211);
    const target28=()=>gloveGoal.clone().add(clearance.clone().sub(glove.position).applyQuaternion(q));
`)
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

