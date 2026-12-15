from pathlib import Path
from playwright.sync_api import sync_playwright
import ast,json
d=Path(__file__).resolve().parent
probe=next(ast.literal_eval(n.value) for n in ast.parse((d/'rallies.py').read_text()).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='probe')
probe += """;const mk=AudioContext.prototype.createBufferSource;AudioContext.prototype.createBufferSource=function(){const s=mk.call(this),old=s.start.bind(s);s.start=(...a)=>{const r=old(...a);if(s.buffer.kind==='wind'&&!window.qaTriggered){window.qaTriggered=true;queueMicrotask(()=>{window.qaAtPause=[V06.snapshot.sim,V06.snapshot.phase,performance.now(),this.currentTime];window.dispatchEvent(new KeyboardEvent('keydown',{code:'Escape',key:'Escape',bubbles:true,cancelable:true}));window.dispatchEvent(new KeyboardEvent('keyup',{code:'Escape',key:'Escape',bubbles:true}))})}return r};return s};"""
out={};errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(d.parents[1]/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':360,'height':240},offline=True);p.add_init_script(probe);p.on('pageerror',lambda e:errors.append(str(e)));p.goto((d/'observed.html').as_uri());p.wait_for_function('!!window.V06')
 p.evaluate("""()=>{let put=(id,v)=>document.getElementById(id).value=v;put('distanceNumber',16);put('session-seed',15);for(const s of ['partner','player']){for(const [k,v] of Object.entries({speed:82,rpm:2400,axis:0,gyro:0}))put('pitch-'+s+'-'+k,v);for(const [k,v] of Object.entries({gain:2,rightCm:s==='player'?24:0,upCm:s==='player'?25:0,radiusCm:0}))put('control-'+s+'-'+k,v)}}""")
 def save():
  out.update(p.evaluate("()=>({hits:qaHits,starts:qaStarts,ends:qaEnds,events:V06.trace.filter(e=>['release','ground','catch','edge','lock','pause','resume','grip-first-step','transfer','job-failed'].includes(e.type)).map(e=>[e.type,e.t,e.side]),snapshot:V06.snapshot})"));out['errors']=errors;(d/'settled-pause.json').write_text(json.dumps(out,indent=2))
 try:
  p.click('#startBtn');p.keyboard.press('r')
  p.wait_for_function("qaStarts.some(e=>e[0]==='wind')",timeout=150000)
  p.wait_for_selector('#resumeBtn');out['trigger']=p.evaluate('qaAtPause')
  mark=lambda:p.evaluate("()=>({wall:performance.now(),audioState:qaContext.state,audioTime:qaContext.currentTime,sim:V06.snapshot.sim,phase:V06.snapshot.phase,starts:qaStarts.slice(),ends:qaEnds.slice(),locked:!!document.pointerLockElement})")
  out['paused']=mark();p.wait_for_timeout(1250);out['still']=mark()
  p.click('#resumeBtn');p.wait_for_function('!!document.pointerLockElement')
  p.wait_for_function("V06.trace.some(e=>['catch','edge','ground'].includes(e.type))",timeout=120000)
  out['after']=mark();p.evaluate('document.exitPointerLock()');p.wait_for_function('!document.pointerLockElement')
  out['lost']=mark();p.keyboard.press('Escape');p.wait_for_selector('#resumeBtn');p.click('#resumeBtn');p.wait_for_function('!!document.pointerLockElement');out['reentered']=mark();p.wait_for_function("qaContext.state==='running'");out['settled']=mark()
 except Exception as e:out['failure']=str(e)[:300]
 save();b.close()
