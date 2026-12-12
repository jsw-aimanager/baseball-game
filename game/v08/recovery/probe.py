"""Controlled launch against the actual opponent. No target or hand override."""
from pathlib import Path
import os
runner=Path(__file__).resolve().parents[1]/'verify_contact.py'
exec(runner.read_text().split('with sync_playwright() as api:')[0].replace('Path(__file__)','runner'))
TEST="""
window.field=([kind,x,z,y,vx,vy,vz,limit])=>{
 window.__contactTest=true;
 document.querySelector('#distanceNumber').value=16;document.querySelector('#session-seed').value=15;
 start();clock=()=>sim;last=sim;readyAt=Infinity;
 for(let i=0;i<180;i++)step(.002);
 const root=partner.root;
 const spawn=root.position.clone().add(new T.Vector3(x,y||BallPhysics.R,z));
 ball.owner=null;ball.attachment=null;ball.phase=kind;
 ball.p.copy(spawn);ball.prev.copy(ball.p);ball.v.set(vx,vy,vz);ball.w=[0,0,0];ball.q=[0,0,0,1];
 ball.releaseTick=ticks;ball.releasedAt=sim;ball.lastThrower='player';ball.params=settings('player');stage='throw';trace.length=0;
 const samples=[];let near=null,back=0,pickAt=null,farLow=0,bounces=0,lastPhase=kind;
 while(sim-ball.releasedAt<limit&&!ball.owner){
  step(.002);
  if(ball.phase==='bounce'&&lastPhase!=='bounce')bounces++;
  lastPhase=ball.phase;
  const frame=contactFrame('partner',aiPicking?aiPickHand:ball.owner?ball.attachment:'glove');
  const delta=ball.p.clone().sub(root.position).setY(0);
  const forward=new T.Vector3(0,0,-1).applyQuaternion(root.quaternion);
  const speed=aiVel.length(),along=forward.dot(aiVel);
  if(along<-.2)back+=2;
  const a=actors.partner;
  if(a.low>.3&&delta.length()>1.1)farLow+=2;
  const row={ms:sim-ball.releasedAt,p:arr(ball.p),v:arr(ball.v),phase:ball.phase,root:arr(root.position),yaw:aiYaw,
   dist:delta.length(),along,speed,face:forward.dot(delta.normalize()),low:a.low,form:a.pickForm,hand:aiPicking?aiPickHand:null,
   socket:arr(frame.position),normal:arr(frame.normal),gap:frame.position.distanceTo(ball.p),shoulder:arr(wp(humanBodies.partner.leftShoulder)),
   goal:arr(a.armTarget),hip:arr(wp(humanBodies.partner.body.skeleton.getBoneByName('Hips')))};
  if(!near||row.gap<near.gap)near=row;
  if(!pickAt&&aiPicking)pickAt=row;
  if(row.ms%80===0||ball.owner)samples.push(row);
 }
 return {owner:ball.owner,attachment:ball.attachment,bounces,pickAt,near,back,farLow,last:samples.at(-1),samples,
  events:trace.filter(e=>['catch','edge','pocket-contact'].includes(e.type))};
}
"""
cases={k:['rest',x,z,0,0,0,0,ms] for k,x,z,ms in [('front',0,.42,1900),('behind',0,-2.5,4300),('side',-2,.2,3900),('nearback',0,-.25,3200),('feet',0,0,3100)]}
for vy in [-6,-5,-4,-3,-2,-1,0,1,2,2.5,3,3.5,4,4.5,5,7]:
 cases['air'+str(vy)]=['flight',0,9,1.7,0,vy,-18,820]
for x in [-.5,.45,-.2,.2]:
 for vy in [-4,3,4]:cases[f'lat{x}_{vy}']=['flight',x,9,1.7,0,vy,-18,820]
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 p,err=local_page(b,instrument(source));out={}
 for name in os.getenv('NAMES',' '.join(cases)).split():
  r=p.evaluate('field',cases[name]);assert not err,err
  out[name]=r;n=r['near'];a=r['pickAt']
  print(name,r['owner'],r['bounces'],r['back'],r['farLow'],a and round(a['dist'],2),n['ms'],round(n['gap'],3),*[round(n[k][1],3) for k in ['p','socket','goal','hip']],flush=True)
  args.output.write_text(json.dumps(out,separators=(',',':')))
 b.close()
