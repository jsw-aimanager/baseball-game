from pathlib import Path
from playwright.sync_api import sync_playwright
import ast,json
d=Path(__file__).resolve().parent
probe=next(ast.literal_eval(n.value) for n in ast.parse((d/'rallies.py').read_text()).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='probe')
out={};errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(d.parents[1]/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':360,'height':240},offline=True);p.add_init_script(probe);p.on('pageerror',lambda e:errors.append(str(e)));p.goto((d/'observed.html').as_uri());p.wait_for_function('!!window.V06')
 p.evaluate("""()=>{let put=(id,v)=>document.getElementById(id).value=v;put('distanceNumber',8);put('session-seed',15);for(const s of ['partner','player']){for(const [k,v] of Object.entries({speed:82,rpm:2400,axis:0,gyro:0}))put('pitch-'+s+'-'+k,v);for(const [k,v] of Object.entries({gain:2,rightCm:s==='player'?24:0,upCm:s==='player'?25:0,radiusCm:0}))put('control-'+s+'-'+k,v)}}""")
 def save():
  out.update(p.evaluate("()=>({hits:qaHits,starts:qaStarts,ends:qaEnds,events:V06.trace.filter(e=>['release','ground','catch','edge','lock','pause','resume','grip-first-step','transfer','job-failed'].includes(e.type)).map(e=>[e.type,e.t,e.side]),snapshot:V06.snapshot})"));out['errors']=errors;(d/'continuous.json').write_text(json.dumps(out,indent=2))
 try:
  p.click('#startBtn');p.keyboard.press('r')
  for i in range(5):
   p.wait_for_function("V06.snapshot.owner==='player'",timeout=120000)
   p.mouse.down();p.wait_for_timeout(1100);p.mouse.up()
   p.wait_for_function("i=>V06.trace.filter(e=>e.type==='release'&&e.side==='player').length>i",arg=i,timeout=120000)
   p.wait_for_function("i=>V06.snapshot.returns>i||V06.trace.slice(V06.trace.findLastIndex(e=>e.type==='release'&&e.side==='player')).some(e=>e.type==='ground')",arg=i,timeout=120000)
   save();print(i,out['snapshot']['returns'],out['events'][-3:],flush=True)
   if out['snapshot']['returns']<=i:break
   p.keyboard.press('r')
 except Exception as e:out['failure']=str(e)[:300]
 save();b.close()
