"""Rigidly translate BOTH endpoint samples by the same offset at contact.
True selected-hand motion is sampled either side of a scheduled pose update.
The original physics, roll and ownership tests execute unchanged."""
from pathlib import Path
folder=Path(__file__).resolve().parent
exec((folder/'slow.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST=TEST.replace('for(let i=0;i<480;i++)step(.002);','for(let i=0;i<window.poseAge;i++)step(.002);').replace('while(ticks%4!==0)','while(ticks%4!==3)')
a=TEST.index(" if(mode!=='native')")
b=TEST.index(" step(.002);",a)
TEST=TEST[:a]+"""
 window.slowArmed={hand,socket:frame.position.clone(),planned:goal,offset:shift};window.slowTrace=null;
"""+TEST[b:]
hook=' ball.prev.copy(ball.p);ball.prevVelocity=ball.v.clone();'
assert source.count(hook)==1
source=source.replace(hook,"""
 if(window.slowArmed?.planned){
  const old=window.slowArmed;
  const root=humanBodies.player.root,at=contactFrame('player',old.hand);
  old.offset.copy(old.planned).sub(at.position);
  old.socket.add(old.offset);
  root.position.copy(root.parent.worldToLocal(wp(root).add(old.offset)));
  root.updateMatrixWorld(true);
 }
"""+hook)
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());data=[]
 for key in ['e','q']:
  for age in [180,360]:
   for speed in [0,.04,.06]:
    p,errors=local_page(b,instrument(source))
    p.evaluate('x=>groundSetup({x,z:-.42,speed:0,crouch:0})',.02 if key=='e' else -.12)
    p.keyboard.press(key)
    p.evaluate('n=>{window.poseAge=n;preSlow()}',age)
    r=p.evaluate('a=>runSlow(a)',dict(hand='glove' if key=='e' else 'bare',mode='matched',speed=speed,gap=.02))
    assert not errors and r['phase']==('rolling' if speed else 'rest'),(errors,r)
    r.update(key=key,age=age,mode='matched')
    print(key,age,speed,r['request'],r['owner'],round(r['beforeGap'],6),round(r['afterGap'],6),round(r['dot'],5),round(r['relativeDot'],5),flush=True)
    data.append(r);args.output.write_text(json.dumps(data,separators=(',',':')));p.close()
 b.close()
