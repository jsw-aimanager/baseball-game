from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
d=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM',str(d.parent/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell')),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':480,'height':320});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.add_init_script("""window.profileAudio={contexts:0,bufferBytes:0,buffers:[],plays:[],starts:[],resume:[],shift:[]};const C=AudioContext;window.AudioContext=class extends C{constructor(...a){const t=performance.now();super(...a);profileAudio.contexts++;profileAudio.contextMs=performance.now()-t;profileAudio.openTime=t}createBuffer(c,n,h){profileAudio.buffers.push([c,n,h]);profileAudio.bufferBytes+=4*c*n;return super.createBuffer(c,n,h)}resume(){profileAudio.resume.push(performance.now());return super.resume()}createBufferSource(){const s=super.createBufferSource(),old=s.start.bind(s);s.start=(...args)=>{profileAudio.plays.push([V06.snapshot.sim,s.buffer.length]);return old(...args)};return s}};document.addEventListener('click',e=>{if(e.target.id==='startBtn')profileAudio.starts.push(performance.now())},true)""")
 p.goto(next(d.glob('*Q-recovery.html')).as_uri());p.wait_for_function('!!window.V06')
 p.evaluate("""([d,miss])=>{let put=(id,v)=>document.getElementById(id).value=v;put('distanceNumber',d);put('session-seed',15);for(const s of ['partner','player']){for(const [k,v] of Object.entries({speed:82,rpm:2400,axis:0,gyro:0}))put('pitch-'+s+'-'+k,v);for(const [k,v] of Object.entries({gain:2,rightCm:miss?65:0,upCm:0,radiusCm:0}))put('control-'+s+'-'+k,v)}}""",[16,False])
 p.evaluate("""()=>{const orig=V06.shiftKey;V06.shiftKey=function(e,down){const t=performance.now();const r=orig.call(this,e,down);if(down)profileAudio.shift.push([V06.snapshot.sim,performance.now()-t]);return r}}""")
 rows=[]
 for mute in [True,False]:
  p.locator('#home details summary').click()
  p.locator('#foleyMute').set_checked(mute)
  p.locator('#home details summary').click()
  p.click('#startBtn');p.keyboard.press('r')
  p.wait_for_function("V06.trace.some(e=>e.type==='release')",timeout=120000);p.keyboard.press('Shift');p.wait_for_function("V06.trace.some(e=>['catch','ground','edge'].includes(e.type))",timeout=120000)
  rows.append(p.evaluate("({profile:profileAudio,events:V06.trace.filter(e=>['ground','catch','edge','release','parry'].includes(e.type)).map(e=>[e.type,e.t])})"))
  (d/'audio-profile.json').write_text(json.dumps(rows));p.keyboard.press('Escape');p.click('#exitBtn')
 assert not errors,errors
 (d/'audio-profile.json').write_text(json.dumps(rows));b.close()
