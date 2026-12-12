import {Quaternion,Vector3} from '../../../../game/v05-release/vendor/three.module.js';
// Operate on the pose consumed by the renderer. Use the original marker
// offsets in foot space and measure them again by FK after the solve.
export function supportSolver(joints){
 const v=a=>new Vector3(...a), q=a=>new Quaternion(...a);
 const indices=Object.fromEntries(joints.map(([id],i)=>[id,i]));
 const offsets=joints.map(([,p,h])=>p<0?v(h):v(h).sub(v(joints[p][2])));
 const chains=['Left','Right'].map(side=>['UpLeg','Leg','Foot','ToeBase'].map(k=>indices[side+k]));
 const anchors=new Map(),local=new Map();
 let prev=null,count=0,start=null;
 function fk(root,b){
  const points=[],world=[];
  for(const [j,[,p]] of joints.entries()){
   points[j]=p<0?root.clone():offsets[j].clone().applyQuaternion(world[p]).add(points[p]);
   world[j]=p<0?b[j].clone():world[p].clone().multiply(b[j]);
  }
  return {points,world};
 }
 function solve(root,b,yaw,contacts,change){
  const turn=new Quaternion().setFromAxisAngle(new Vector3(0,1,0),-yaw);
  const pose=b.map(q);pose[0].premultiply(turn);
  const pos=v(root),old=prev?.pos.clone()||pos.clone();
  const source=fk(pos,pose), active=new Map();
  for(const [id,p] of contacts){
   const chain=chains[Number(id.startsWith('Right'))],j=chain[id.endsWith('toe')?3:2];
   if(!local.has(id))local.set(id,v(p).sub(source.points[j]).applyQuaternion(source.world[j].clone().invert()));
   active.set(id,j);
  }
  for(const id of anchors.keys())if(!active.has(id))anchors.delete(id);
  if(change&&prev){
   count=14;
   start={pose:prev.pose,offset:prev.pos.clone().sub(pos)};
  }
  if(count){
   const t=count--/14,k=t*t*(3-2*t);
   pos.addScaledVector(start.offset,k);
   pose.forEach((r,j)=>r.slerp(start.pose[j],k));
  }
  const marker=(f,id,j)=>local.get(id).clone().applyQuaternion(f.world[j]).add(f.points[j]);
  // While both ends remain planted, retain toe flexion. When a second
  // contact lands, translate it by the already planted point's correction.
  for(const [,,ankle,toe] of chains){
   if(prev&&[...anchors.keys()].filter(id=>[ankle,toe].includes(active.get(id))).length===2)
    pose[toe]=prev.pose[toe].clone();
  }
  let f=fk(pos,pose);
  for(const [id,j] of active)if(!anchors.has(id)){
   const mate=[...anchors.keys()].find(key=>key.slice(0,4)===id.slice(0,4));
   const point=marker(f,id,j);
   if(mate)point.add(anchors.get(mate)).sub(marker(f,mate,active.get(mate)));
   anchors.set(id,point);
  }
  const targets=[];
  for(const [hip,knee,ankle,toe] of chains){
   const keys=[...active].filter(([,j])=>j===ankle||j===toe);
   if(!keys.length)continue;
   const foot=f.world[ankle].clone();
   if(keys.length===2){
    const [[a,i],[b,j]]=keys;
    const from=marker(f,b,j).sub(marker(f,a,i)).normalize();
    const to=anchors.get(b).clone().sub(anchors.get(a)).normalize();
    foot.premultiply(new Quaternion().setFromUnitVectors(from,to));
   }
   const target=new Vector3();
   for(const [id,j] of keys){
    const off=marker(f,id,j).sub(f.points[ankle]).applyQuaternion(f.world[ankle].clone().invert()).applyQuaternion(foot);
    target.add(anchors.get(id)).sub(off);
   }
   target.divideScalar(keys.length);
   targets.push({hip,knee,ankle,foot,target});
  }
  // Move the pelvis only as far as needed to keep either leg within reach.
  for(let pass=0;pass<3;pass++)for(const {hip,knee,ankle,target} of targets){
   const delta=target.clone().sub(f.points[hip]).sub(pos).add(f.points[0]);
   const excess=delta.length()-offsets[knee].length()-offsets[ankle].length()+.001;
   if(excess>0)pos.add(delta.setLength(excess));
  }
  pos.sub(old).clampLength(0,.035).add(old);
  f=fk(pos,pose);
  for(const {hip,knee,ankle,foot,target} of targets){
   const a=f.points[hip],u=target.clone().sub(a),d=Math.max(.001,u.length());u.normalize();
   const l=offsets[knee].length(),m=offsets[ankle].length();
   const x=Math.min(l,(d*d+l*l-m*m)/(2*d)),h=Math.sqrt(Math.max(0,l*l-x*x));
   const axis=f.points[knee].clone().sub(a);axis.addScaledVector(u,-axis.dot(u)).normalize();
   const kneeGoal=a.clone().addScaledVector(u,x).addScaledVector(axis,h);
   const swing=(j,k,p,t)=>new Quaternion().setFromUnitVectors(f.points[k].clone().sub(f.points[j]).normalize(),t.clone().sub(p).normalize()).multiply(f.world[j]);
   const high=swing(hip,knee,a,kneeGoal),low=swing(knee,ankle,kneeGoal,target);
   pose[hip]=f.world[joints[hip][1]].clone().invert().multiply(high);
   pose[knee]=high.clone().invert().multiply(low);
   pose[ankle]=low.clone().invert().multiply(foot);
  }
  f=fk(pos,pose);
  const drift=Math.max(0,...[...active].map(([id,j])=>marker(f,id,j).distanceTo(anchors.get(id))));
  const moved=old.distanceTo(pos);
  prev={pos,pose};
  const output=pose.map(r=>r.toArray());output[0]=turn.invert().multiply(pose[0]).toArray();
  return {b:output,root:pos.toArray(),drift,moved};
 }
 return solve;
}
