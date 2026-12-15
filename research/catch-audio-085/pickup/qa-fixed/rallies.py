from pathlib import Path
from playwright.sync_api import sync_playwright
import json
d=Path(__file__).resolve().parent
game=next(d.glob('*Q-audio-pause.html'))
instrument="""window.qaHits.push({side,radial,edge:contact.edge,speed:contact.speed,sim});"""
s=game.read_text()
needle="playFoley(contact.edge?'edge':radial<.034?'pop':'normal'"
assert s.count(needle)==1
(d/'observed.html').write_text(s.replace(needle,instrument+needle))
probe="""window.qaHits=[];window.qaStarts=[];window.qaEnds=[];window.qaCtx=[];window.qaResume=[];window.qaClick=[];const kinds=['step','arm','pop','edge','normal','wind','spin','ground'];const Base=AudioContext;window.AudioContext=class extends Base{constructor(...args){const t=performance.now();super(...args);this.k=0;window.qaContext=this;qaCtx.push([t,performance.now()])}createBuffer(...args){const a=super.createBuffer(...args);a.kind=kinds[this.k++];return a}resume(){qaResume.push(performance.now());return super.resume()}createBufferSource(){const s=super.createBufferSource(),start=s.start.bind(s),stop=s.stop.bind(s);s.start=(...a)=>{qaStarts.push([s.buffer.kind,V06.snapshot.sim,performance.now()]);s.addEventListener('ended',()=>qaEnds.push([s.buffer.kind,performance.now()]));return start(...a)};return s}};addEventListener('click',e=>{if(e.target.id==='startBtn')qaClick.push(performance.now())},true);"""
rows=[];errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(d.parents[1]/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':360,'height':240},offline=True);p.add_init_script(probe);p.on('pageerror',lambda e:errors.append(str(e)));p.goto((d/'observed.html').as_uri());p.wait_for_function('!!window.V06')
 for i,(x,y) in enumerate([(0,0),(4,0),(-4,0),(0,4),(0,-4),(7,0),(-7,0),(0,7),(0,-7),(2,2),(-2,2),(5,5),(-5,-5)]):
  p.evaluate("""([x,y])=>{const put=(id,v)=>document.getElementById(id).value=v;put('distanceNumber',8);put('session-seed',15);for(const s of ['partner','player']){for(const [k,v] of Object.entries({speed:82,rpm:2400,axis:0,gyro:0}))put('pitch-'+s+'-'+k,v);for(const [k,v] of Object.entries({gain:2,rightCm:x,upCm:y,radiusCm:0}))put('control-'+s+'-'+k,v)}qaHits.length=qaStarts.length=0}""",[x,y])
  if i in (1,2):
   p.locator('#home details summary').click();p.locator('#foleyMute').set_checked(i==1);p.locator('#home details summary').click()
  p.click('#startBtn');p.keyboard.press('r')
  p.wait_for_function("V06.trace.some(e=>['catch','edge','ground'].includes(e.type))",timeout=180000)
  row=p.evaluate("()=>({hits:qaHits.slice(),starts:qaStarts.slice(),events:V06.trace.filter(e=>['pocket-contact','ground','catch','edge','release'].includes(e.type)).map(e=>[e.type,e.t]),locked:!!document.pointerLockElement,contexts:qaCtx.length,startMs:qaResume.at(-1)-qaClick.at(-1)})")
  row.update(index=i,x=x,y=y,muted=i==1);p.keyboard.press('Escape');p.wait_for_selector('#resumeBtn');row['unlocked']=p.evaluate('!document.pointerLockElement');n=p.evaluate('qaStarts.length');p.wait_for_timeout(1250);row['pauseExtra']=p.evaluate('qaStarts.length')-n
  p.click('#resumeBtn');p.wait_for_function('!!document.pointerLockElement');p.wait_for_timeout(100);row['resumeExtra']=p.evaluate('qaStarts.slice('+str(n)+')');p.keyboard.press('Escape');p.click('#exitBtn');rows.append(row)
  (d/'rallies.json').write_text(json.dumps(dict(rows=rows,errors=errors),indent=2));print(i,x,y,row['starts'],row['hits'],flush=True)
  observed={n for r in rows for n,*_ in r['starts']}; 
  if i>=4 and {'pop','edge','normal'}<=observed:break
 b.close()
