"""Isolate ground contact using real player keys with a *test-only* loose ball.
The production HTML is read, never written by this probe. Use --candidate and --output."""
from pathlib import Path
import os, math, base64
here=Path(__file__).resolve().parent
runner=here.parent/'verify_contact.py'
exec(runner.read_text().split('with sync_playwright() as api:')[0].replace('Path(__file__)','runner'))
TEST="""
window.groundSetup=({x,z,speed,crouch})=>{
 window.__contactTest=true;
 document.getElementById('session-seed').value='15';
 document.getElementById('distanceNumber').value='16';
 start();clock=()=>sim;last=sim;accumulator=0;readyAt=Infinity;
 for(let i=0;i<200;i++)step(.002);
 ball.owner=null;ball.attachment=null;ball.phase=speed?'rolling':'rest';ball.lastThrower='partner';
 ball.releaseTick=ticks;ball.releasedAt=sim;ball.params=settings('partner');
 ball.p.set(x,BallPhysics.R,z);ball.prev.copy(ball.p);ball.v.set(0,0,speed);ball.w=[speed/BallPhysics.R,0,0];ball.q=[0,0,0,1];
 trace.length=0;stage='receive';
 window.startGround=sim;
};
window.groundAdvance=({until,hand})=>{
 const out=[],h=humanBodies.player;
 const pos=n=>wp(h.body.skeleton.getBoneByName(n));
 const deg=(a,b,c)=>Math.round(a.clone().sub(b).angleTo(c.clone().sub(b))*180/Math.PI*10)/10;
 while(sim-startGround<until){
  step(.002);
  if(ticks%4!==0&&ball.owner===null)continue;
  const grip=contactFrame('player',hand);
  const L=hand==='bare'?'Right':'Left';
  const sh=pos(L+'Arm'),el=pos(L+'ForeArm'),wr=pos(L+'Hand'),hips=pos('Hips'),knee=pos(L+'Leg'),ank=pos(L+'Foot'),thigh=pos(L+'UpLeg');
  const ballGoal=ball.p.clone().sub(grip.position).add(wr);
  const row={ms:sim-startGround,
    gap:grip.position.distanceTo(ball.p),owner:ball.owner,request:pick?.hand,low:actors.player.low,form:actors.player.pickForm,
    phase:ball.phase,ball:arr(ball.p),socket:arr(grip.position),shoulder:arr(sh),elbow:arr(el),wrist:arr(wr),hips:arr(hips),foot:arr(ank),
    needed:sh.distanceTo(ballGoal),arm:sh.distanceTo(el)+el.distanceTo(wr),elbowDeg:deg(sh,el,wr),kneeDeg:deg(thigh,knee,ank),
    target:arr(actors.player.armTarget),normal:arr(grip.normal),controller:arr(player.root.position),face:arr(pos('Head'))};
  out.push(row);
  if(ball.owner)break;
 }
 return out;
};
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());p,errors=local_page(b,instrument(source))
 report=[]
 cases=json.loads(os.getenv('GROUND','[["e",0.02,-0.42,0,0],["q",-0.12,-0.42,0,0],["e",0.02,-0.42,0,1],["q",-0.12,-0.42,0,1],["e",0.02,-0.92,0,0],["q",-0.12,-0.92,0,0],["e",0.02,-1.25,0.9,0],["q",-0.12,-1.25,0.9,0],["e",0.02,-1.5,0,0],["e",0.02,-0.92,0,2],["none",0.02,-0.42,0,0]]'))
 for key,x,z,speed,crouch in cases:
  hand='bare' if key=='q' else 'glove'
  p.evaluate('a=>groundSetup(a)',dict(x=x,z=z,speed=speed,crouch=crouch))
  if crouch==1:p.keyboard.down('c')
  if key!='none':p.keyboard.press(key)
  def advance(ms):return p.evaluate('a=>groundAdvance(a)',dict(until=ms,hand=hand))
  rows=advance(200)
  if crouch==2:p.keyboard.press('a')
  if not rows[-1]['owner']:rows+=advance(2500)
  if crouch==1:p.keyboard.up('c')
  events=p.evaluate("V06.trace.filter(e=>e.type.startsWith('pickup')||['pocket-contact','catch','edge'].includes(e.type))")
  assert not errors,errors
  n=min(rows,key=lambda r:r['gap'])
  print(key,x,z,speed,crouch,n['owner'],n['ms'],*[round(n[k],4) for k in ['gap','needed','arm','kneeDeg','elbowDeg']],n['socket'],[e['type'] for e in events],flush=True)
  report.append(dict(key=key,x=x,z=z,speed=speed,crouch=crouch,nearest=n,events=events,samples=rows))
  args.output.write_text(json.dumps(report,separators=(',',':')))
 b.close()
