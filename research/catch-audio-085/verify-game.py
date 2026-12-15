from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
root=Path(__file__).resolve().parent
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM',str(root.parent/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell')),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 rows=[]
 for distance,shift,miss in [(8,False,False),(16,True,False),(30,False,True)]:
  page=browser.new_page(viewport={'width':480,'height':320});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.add_init_script("""window.notes=[];window.contexts=0;const Base=AudioContext;window.AudioContext=class extends Base{constructor(...args){super(...args);contexts++}createBufferSource(){const s=super.createBufferSource(),old=s.start.bind(s);s.start=(...args)=>{notes.push({n:s.buffer.length,t:window.V06?.snapshot.sim});return old(...args)};return s}createWaveShaper(){const n=super.createWaveShaper(),a=this.createAnalyser();n.connect(a);let buf=new Float32Array(a.fftSize);setInterval(()=>{a.getFloatTimeDomainData(buf);for(const x of buf)window.peak=Math.max(window.peak||0,Math.abs(x))},10);return n}};""")
  page.goto(next(root.glob('*trial.html')).as_uri());page.wait_for_function('!!window.V06')
  page.evaluate("""([d,miss])=>{let put=(id,v)=>document.getElementById(id).value=v;put('distanceNumber',d);put('session-seed',15);for(const s of ['partner','player']){for(const [k,v] of Object.entries({speed:82,rpm:2400,axis:0,gyro:0}))put('pitch-'+s+'-'+k,v);for(const [k,v] of Object.entries({gain:2,rightCm:miss?65:0,upCm:0,radiusCm:0}))put('control-'+s+'-'+k,v)}}""",[distance,miss])
  page.click('#startBtn');page.keyboard.press('r')
  page.wait_for_function("V06.trace.some(e=>e.type==='release')",timeout=120000)
  if shift:page.keyboard.press('Shift')
  page.wait_for_function("V06.trace.some(e=>['ground','catch','edge'].includes(e.type))",timeout=120000)
  page.wait_for_timeout(500)
  rows.append(dict(distance=distance,shift=shift,missIntent=miss,errors=errors,**page.evaluate("""()=>({peak:window.peak||0,contexts,notes,events:V06.trace.filter(e=>!['near-hand','sweep04'].includes(e.type)).map(e=>[e.type,e.t])})""")))
  page.close();(root/'game-browser.json').write_text(json.dumps(rows,indent=2))
 browser.close()
