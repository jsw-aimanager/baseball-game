"""Sample rendered bones and lowest visible vertices across pickup and recovery.
Inputs are real keyboard events. The initial loose ball and clock are test fixtures."""
from pathlib import Path
import math
folder=Path(__file__).resolve().parent
exec((folder/'ground_view.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST+="""
window.followGround=(hand,until)=>{
 const result=[];
 while(sim-startGround<until){
  step(.002);
  if(ticks%4!==0&&sim!==ball.caughtAt)continue;
  const h=humanBodies.player, frame=contactFrame('player',hand),pos=n=>arr(wp(h.body.skeleton.getBoneByName(n)));
  const sample={ms:sim-startGround,gap:ball.p.distanceTo(frame.position),socket:arr(frame.position),
    owner:ball.owner,hand:ball.attachment,ball:arr(ball.p),normal:arr(frame.normal),active:pick?.hand,
    head:pos('Head'),hips:pos('Hips'),left:pos('LeftFoot'),right:pos('RightFoot'),
    lk:pos('LeftLeg'),rk:pos('RightLeg'),lw:pos('LeftHand'),rw:pos('RightHand'),
    eye:arr(eye6()),yaw:cameraYaw,pitch:cameraLookTarget};
  if(ticks%16===0||sim===ball.caughtAt){
   const skin=groundInspect(hand,false).skin;
   sample.floor=[skin.glove.min[1],skin.right.min[1]];
   sample.surface=[skin.glove.gap,skin.right.gap];
  }
  result.push(sample);
 }
 return result;
}
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());records=[]
 for key in ['e','q']:
  for mode in ['stand','crouch','cancel','pause','back','none']:
   hand='glove' if key=='e' else 'bare'
   p,errors=local_page(b,instrument(source))
   p.evaluate('a=>groundSetup(a)',dict(x=.02 if key=='e' else -.12,z=.42 if mode=='back' else -.42,speed=0,crouch=0))
   def advance(ms):return p.evaluate('a=>followGround(a.hand,a.until)',dict(hand=hand,until=ms))
   if mode=='crouch':p.keyboard.down('c')
   advance(800)
   if mode!='none':p.keyboard.press(key)
   rows=advance(1000)
   if mode=='cancel':p.keyboard.press('a')
   if mode=='pause':
    p.keyboard.press('Escape')
    p.click('#resumeBtn')
   rows+=advance(2000)
   if mode=='crouch':p.keyboard.up('c')
   rows+=advance(3800)
   ev=p.evaluate("V06.trace.filter(e=>e.type.startsWith('pickup')||['pocket-contact','catch','edge','pause','resume'].includes(e.type))")
   assert not errors,errors
   print(key,mode,rows[-1]['owner'],[round(min(s['floor'][i] for s in rows if 'floor' in s),4) for i in [0,1]],[(e['type'],e['t']) for e in ev],flush=True)
   records.append(dict(key=key,mode=mode,events=ev,rows=rows))
   args.output.write_text(json.dumps(records,separators=(',',':')))
   p.close()
 b.close()
