"""Ground repro only. Step the shipping tick at 20 Hz and capture each render without time warping."""
from pathlib import Path
import subprocess
folder=Path(__file__).resolve().parent
exec((folder/'ground_probe.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST+="""
window.recordPose=(name)=>{
 const now=sim+50;clock=()=>now;last=sim;
 window.__contactTest=false;V06.tick(now);window.__contactTest=true;
 clock=()=>sim;
 const h=humanBodies.player,frame=contactFrame('player',name);
 const sc=point=>arr(point.clone().project(camera));
 const capture=renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1];
 return {capture,ms:sim-startGround,owner:ball.owner,
   p:arr(ball.p),socket:arr(frame.position),eye:arr(camera.position),yaw:cameraYaw,pitch:cameraLook,fov:camera.fov,
   shoulder:arr(wp(name==='bare'?h.visibleGrip.parent.parent.parent:h.leftShoulder)),
   head:arr(wp(h.body.skeleton.getBoneByName('Head'))),hips:arr(wp(h.body.skeleton.getBoneByName('Hips'))),
   leftFoot:arr(wp(h.body.skeleton.getBoneByName('LeftFoot'))),rightFoot:arr(wp(h.body.skeleton.getBoneByName('RightFoot'))),
   gap:frame.position.distanceTo(ball.p),ballView:sc(ball.p),handView:sc(frame.position),
   looking:document.pointerLockElement===canvas};
}
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 result={}
 for key,x in [('e',.02),('q',-.12)]:
  for mode in ['eye','side']:
   p,errors=local_page(b,instrument(source))
   p.evaluate("document.querySelector('#shadow-mode').value='off'")
   p.evaluate('a=>groundSetup(a)',dict(x=x,z=-.42,speed=0,crouch=0))
   p.keyboard.down('ArrowDown');p.evaluate('groundAdvance({until:1250,hand:"glove"})');p.keyboard.up('ArrowDown')
   if mode=='side':p.keyboard.press('v')
   hand='bare' if key=='q' else 'glove'
   frames=[];name=args.output.stem+'-'+key+'-'+mode
   pipe=subprocess.Popen(['ffmpeg','-nostdin','-y','-loglevel','error','-f','mjpeg','-r','20','-i','pipe:0','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-threads','2','-movflags','+faststart',str(args.output.with_name(name+'.mp4'))],stdin=subprocess.PIPE)
   for i in range(68):
    if i==9:p.keyboard.press(key)
    f=p.evaluate('h=>recordPose(h)',hand)
    pipe.stdin.write(base64.b64decode(f.pop('capture')))
    f['offset']=f['ms']-1700
    frames.append(f)
   pipe.stdin.close();assert pipe.wait()==0
   assert not errors,errors
   print(name,len(frames),min(r['gap'] for r in frames),frames[-1]['owner'],flush=True)
   result[key+'-'+mode]=frames;args.output.write_text(json.dumps(result,separators=(',',':')))
   p.close()
 b.close()
