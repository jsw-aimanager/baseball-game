from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile,json,os
d=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 f=Path(tmp)/'ground.html'
 src=next(d.glob('*trial.html')).read_text()
 fixture="""window.placeGroundBall=()=>{cameraLook=cameraLookTarget=1.15;cameraYaw=0;const feetPos=feet(sim); actors.partner.action=null;readyAt=Infinity; ball.owner=null;ball.phase='rest';ball.p.set(feetPos.x+.12,BallPhysics.R,-feetPos.z-.42);ball.prev.copy(ball.p);ball.v.set(0,0,0);ball.w=[0,0,0];ball.lastThrower='partner';ball.releaseTick=ticks-200;pick=null;};"""
 f.write_text(src.replace('window.V06={stats083',fixture+'window.V06={stats083'))
 b=pw.chromium.launch(executable_path=str(d.parents[1]/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 out=[]
 for key in ['q','e']:
  p=b.new_page(viewport={'width':480,'height':320});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto(f.as_uri());p.click('#startBtn')
  p.wait_for_function('V06.snapshot.locked')
  p.evaluate('placeGroundBall()');p.keyboard.press(key)
  try:p.wait_for_function("V06.snapshot.owner==='player'||V06.trace.some(e=>e.type.startsWith('pickup-unreachable')||e.type==='pickup-expired'||e.type==='pickup-ai-priority')",timeout=30000)
  except Exception:pass
  out.append({'key':key,'owner':p.evaluate('V06.snapshot.owner'),'errors':errors,'events':p.evaluate("V06.trace.filter(e=>e.type!=='near-hand').map(e=>[e.type,e.t,e.hand])")})
  (d/'pickup-fixed-view.json').write_text(json.dumps(out));p.close()
 b.close()
