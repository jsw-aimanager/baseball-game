
// Integrate a copy as far as the glove plane. Never write state to the live ball.
function readHop(r){
 const forward=new T.Vector3(0,0,-1).applyQuaternion(r.root.quaternion);
 const closing=-ball.v.dot(forward);
 const z=ball.p.clone().sub(r.root.position).dot(forward);
 if(closing<1.55||z<.04||z>closing*.42+.34)return null;
 const plane=.32;
 let state={t:sim/1000,distance:0,p:arr(ball.p),v:arr(ball.v),q:[...ball.q]},spin=[...ball.w];
 let time=0,depth=z;
 for(let i=0;i<42&&depth>plane&&time<.49;i++){
  const dt=Math.min(.014,(depth-plane)/Math.max(.1,-V(state.v).dot(forward)));
  if(dt<.00001)break;
  state=BallPhysics.step(state,dt,{...ball.params,ground:false,angularVelocity:spin});
  time+=dt;
  if(state.p[1]<=BallPhysics.R){
   state.p[1]=BallPhysics.R;
   const hit=state.v[1]<-.8?SphereContact.hit(state.v,spin,[0,1,0],.48,.32):SphereContact.roll(state.v,spin,dt);
   state.v=hit.v;spin=hit.w;
  }
  depth=V(state.p).sub(r.root.position).dot(forward);
 }
 const goal=V(state.p).addScaledVector(forward,plane-depth);
 const rel=goal.clone().sub(r.root.position);
 if(rel.clone().setY(0).length()>1.25)return null;
 const height=T.MathUtils.clamp(goal.y,.085,2.03);
 goal.y=height;
 const normal=V(state.v).negate().normalize();
 if(height<.5)normal.y+=.35;
 // Lower the glove shoulder for a low cross-body reach.
 const across=rel.dot(new T.Vector3(-1,0,0).applyQuaternion(r.root.quaternion));
 const extraLean=T.MathUtils.clamp(across+.035,0,.23)*T.MathUtils.clamp((.75-height)*4,0,1);
 return {goal,normal:normal.normalize(),low:T.MathUtils.clamp((.98-height)/.53,0,1),
   lean:T.MathUtils.clamp(Math.max(0,(.46-height)*2.4)+extraLean,0,.92)};
}
