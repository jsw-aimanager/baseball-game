// Thrower coordinates. Keep the user's bias independent of skill.
// Player points are relative to a fixed 10 m sight plane, never the partner.
function aimDisk(side,seed,index,radius){
 const sample=k=>HumanPitch.random(String(seed),index,'aim:'+side+':'+k);
 const r=radius*Math.sqrt(sample('radius')),theta=2*Math.PI*sample('angle');
 return [r*Math.cos(theta),r*Math.sin(theta)];
}
function aimPlane(side,origin,base,p){
 const c=p.control;
 if(c.aim)return V(c.aim.actual);
 const forward=base.clone().sub(origin).normalize();
 const right=forward.clone().cross(new T.Vector3(0,1,0));
 if(right.lengthSq()<1e-12)right.set(side==='player'?1:-1,0,0);
 right.normalize();
 const up=right.clone().cross(forward).normalize();
 const {rightCm,upCm,radiusCm}=c.aimSettings;
 const radius=radiusCm*(2-c.gain);
 const offset=(v,x,y)=>v.clone().addScaledVector(right,x*.01).addScaledVector(up,y*.01);
 const intended=offset(base,rightCm,upCm);
 const [x,y]=radius?aimDisk(side,sessionSeed,c.index,radius):[0,0];
 const actual=offset(intended,x,y);
 c.aim={base:arr(base),origin:arr(origin),intended:arr(intended),actual:arr(actual),
  right:arr(right),up:arr(up),radiusCm:radius,errorCm:[x,y],
  intendedDir:arr(intended.clone().sub(origin).normalize()),actualDir:arr(actual.clone().sub(origin).normalize())};
 log('aim-sample',{side,index:c.index,aim:c.aim});
 return actual;
}
function lockPlayerAim(p){
 const sight=viewDirection();
 // Relative sight coordinates exclude translation, player height and opponent range.
 aimPlane('player',new T.Vector3(),sight.clone().multiplyScalar(10),p);
 return V(p.control.aim.actualDir);
}
function lockThrow(action){
 if(action.aimLocked)return;
 const snap=action.snapshot,p=snap.params;
 const dir=directed(lockPlayerAim(p),p);
 const rot=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),Math.atan2(-dir.x,-dir.z));
 snap.v=arr(dir.multiplyScalar(p.speed/3.6));
 snap.q=new T.Quaternion(...BallPhysics.initial(p)).premultiply(rot).toArray();
 snap.w=arr(V(BallPhysics.spin(p)).applyQuaternion(rot));
 action.aimLocked=true;
}
