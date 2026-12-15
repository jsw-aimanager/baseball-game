from pathlib import Path
import sys,json
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
f=Path(sys.argv[1]).resolve(); tag=sys.argv[2]; out={};errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(d.parent/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':360,'height':240});p.on('pageerror',lambda e:errors.append(str(e)));p.goto(f.as_uri());p.wait_for_function('!!window.V06')
 p.evaluate("""()=>{let put=(id,v)=>document.getElementById(id).value=v;put('distanceNumber',16);put('session-seed',15);put('shadow-mode','off');for(const s of ['partner','player']){for(const [k,v] of Object.entries({speed:40,rpm:2400,axis:0,gyro:0}))put('pitch-'+s+'-'+k,v);for(const [k,v] of Object.entries({gain:2,rightCm:0,upCm:0,radiusCm:0}))put('control-'+s+'-'+k,v)}window.rows=[];window.sample=(why)=>{const s=V06.snapshot,h=V06.humanBodies.player,coord=n=>n?.matrixWorld.elements.slice(12,15)??null;rows.push({why,wall:performance.now(),time:clock(),sim:s.sim,p:s.p,v:s.v,phase:s.phase,owner:s.owner,feet:s.feet,eye:s.stance.eye,pitch:s.view.pitch,bare:coord(h.visibleGrip),glove:coord(h.visiblePocket),shoulder:coord(h.body.skeleton.getBoneByName('RightArm')),wrist:coord(h.body.skeleton.getBoneByName('RightHand'))})};addEventListener('keydown',e=>{if(e.code==='KeyQ')sample('Q')},true);let prev=-100;function observe(){if(V06.snapshot.sim-prev>=40){sample('frame');prev=V06.snapshot.sim}requestAnimationFrame(observe)}requestAnimationFrame(observe)}""")
 try:
  p.click('#startBtn');print('started',flush=True);p.keyboard.press('r');p.wait_for_function("V06.trace.some(e=>e.type==='release')",timeout=120000)
  p.wait_for_function("V06.snapshot.phase==='rest'",timeout=150000);p.evaluate("sample('rest')");print('rest',p.evaluate('V06.snapshot.p'),flush=True)
  p.keyboard.press('q');p.wait_for_timeout(100)
  exec("for _ in range(240):\n   gap=p.evaluate('V06.snapshot.p[2]+.48+V06.snapshot.feet.z')\n   if abs(gap)<.07:break\n   key='s' if gap>0 else 'w'\n   p.keyboard.down(key);p.wait_for_timeout(min(180,max(20,abs(gap)*65)));p.keyboard.up(key);p.wait_for_timeout(350)");print('walked',p.evaluate('V06.snapshot.feet'),flush=True)
  p.mouse.move(180,120);p.mouse.move(180,620);p.evaluate("sample('aim-down')");p.screenshot(path=d/(tag+'-approach.png'))
  print('aim',p.evaluate('V06.snapshot.view'),flush=True);p.keyboard.press('q');p.wait_for_function("V06.snapshot.owner==='player'||V06.trace.some(e=>e.type==='pickup-expired')",timeout=45000)
  p.screenshot(path=d/(tag+'-contact.png'))
  if p.evaluate("V06.snapshot.owner==='player'"):
   p.mouse.move(180,120)
   p.keyboard.press('r');p.wait_for_selector('#gripDialog[open]',timeout=30000);p.click('#twoGrip');p.click('#gripApply')
   p.mouse.down();p.wait_for_timeout(350);p.mouse.up();p.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='player')",timeout=90000)
 except Exception as e:out['failure']=str(e)[:250]
 out.update(p.evaluate("()=>({rows,events:V06.trace.filter(e=>e.type!=='near-hand'),snapshot:V06.snapshot})"));out['errors']=errors
 (d/(tag+'.json')).write_text(json.dumps(out));print(tag,out.get('failure'),[(e['type'],e['t']) for e in out['events'] if e['type'] in ['release','ground','catch','edge'] or e['type'].startswith('pickup')],errors[:2],flush=True);b.close()
