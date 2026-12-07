from playwright.sync_api import sync_playwright
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v06/evidence/glove-review';HTML=ROOT/'game/v06/index.html'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 results=[]
 for name,yaw,pitch in [('chest',0,0),('high',0,-.95),('scoop',0,1.0),('cross',-.35,.05)]:
  ctx=b.new_context(viewport={'width':960,'height':640},offline=True,record_video_dir=str(OUT/'pose-video'));pg=ctx.new_page();pg.set_content(HTML.read_text());pg.wait_for_function('!!window.V06');pg.click('#startBtn');pg.wait_for_function("V06.trace.some(e=>e.type==='lock'&&e.locked)");pg.evaluate('document.exitPointerLock()');pg.mouse.move(450,300);cursor=[450,300]
  pg.evaluate("""()=>{window.gloveSamples=[];let last=null,t=0;const r=V06.player,close=r.closeGlove;r.closeGlove=(...args)=>{close(...args);const state=V06.snapshot,q=r.glove.getWorldQuaternion(r.root.quaternion.clone()),s={sim:state.sim,...r.gloveTelemetry,q:q.toArray(),owner:state.owner,closure:r.glove.children[0].morphTargetInfluences.slice(),empty:args[2]};if(last){s.angle=q.angleTo(q.clone().fromArray(last));s.dt=(s.sim-t)/1000}last=s.q;t=s.sim;gloveSamples.push(s)}}""")
  for _ in range(5):
   v=pg.evaluate('V06.snapshot.view');dx=(yaw-v['yaw'])/.003;dy=(pitch-v['pitch'])/.0025
   nx=max(8,min(952,cursor[0]+max(-220,min(220,dx))));ny=max(8,min(632,cursor[1]+max(-200,min(200,dy))));pg.mouse.move(nx,ny);cursor[:]=[nx,ny]
  v=pg.evaluate('V06.snapshot.view');delta=pitch-v['pitch']
  if abs(delta)>.03:
   key='ArrowDown' if delta>0 else 'ArrowUp';pg.keyboard.down(key);pg.wait_for_timeout(abs(delta)/.8*1000);pg.keyboard.up(key)
  pg.wait_for_timeout(550);pg.screenshot(path=str(OUT/f'pose-{name}-first.png'));pg.keyboard.press('v');pg.screenshot(path=str(OUT/f'pose-{name}-side.png'));pg.keyboard.press('v');pg.keyboard.press('Shift');pg.wait_for_timeout(70);pg.screenshot(path=str(OUT/f'pose-{name}-empty.png'));pg.wait_for_timeout(300)
  results.append({'name':name,'state':pg.evaluate('V06.snapshot'),'samples':pg.evaluate('gloveSamples'),'trace':pg.evaluate('V06.trace')});video=pg.video;pg.close();ctx.close();video.save_as(str(OUT/f'pose-{name}.webm'))
 (OUT/'poses.json').write_text(json.dumps({'html_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'cases':results},indent=2));b.close()
