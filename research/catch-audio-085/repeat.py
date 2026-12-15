from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
d=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM',str(d.parent/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell')),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':480,'height':320});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.add_init_script("window.ctxCount=window.played=0;const C=AudioContext;window.AudioContext=class extends C{constructor(...a){super(...a);ctxCount++}createBufferSource(){const s=super.createBufferSource(),old=s.start.bind(s);s.start=(...a)=>{played++;return old(...a)};return s}}")
 p.goto(next(d.glob('*trial.html')).as_uri());p.wait_for_function('!!window.V06')
 p.evaluate("""([d,miss])=>{let put=(id,v)=>document.getElementById(id).value=v;put('distanceNumber',d);put('session-seed',15);for(const s of ['partner','player']){for(const [k,v] of Object.entries({speed:82,rpm:2400,axis:0,gyro:0}))put('pitch-'+s+'-'+k,v);for(const [k,v] of Object.entries({gain:2,rightCm:miss?65:0,upCm:0,radiusCm:0}))put('control-'+s+'-'+k,v)}}""",[8,False])
 rows=[]
 for mute in [True,False]:
  p.locator('#home details summary').click()
  p.locator('#foleyMute').set_checked(mute)
  p.locator('#home details summary').click()
  p.click('#startBtn');p.keyboard.press('r')
  p.wait_for_function("V06.trace.some(e=>['catch','ground','edge'].includes(e.type))",timeout=120000)
  rows.append(p.evaluate("({contexts:ctxCount,played,events:V06.trace.filter(e=>['ground','catch','edge','release'].includes(e.type)).map(e=>[e.type,e.t])})"))
  (d/'repeat-progress.json').write_text(json.dumps(rows));p.keyboard.press('Escape');p.click('#exitBtn')
 assert rows[0]['played']==0 and rows[1]['played']>0 and rows[1]['contexts']==1 and not errors,(rows,errors)
 (d/'repeat.json').write_text(json.dumps(rows));b.close()
