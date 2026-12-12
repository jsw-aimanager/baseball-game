import sys,os,time,json,base64
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[2]/'v0721/tests'))
from browser_setup import browser_launch
def run(b,name):
 w=int(os.getenv('W','570'));p=b.new_page(viewport=dict(width=w,height=int(w*420/570)),offline=True)
 err=[];p.on('pageerror',lambda e:err.append(str(e)))
 p.goto(Path(os.getenv('TARGET',d.parents[1]/'catchball-0.8.1.html')).resolve().as_uri());p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed','15')
 if name.startswith('low'):
  for k in ['나와 파트너의 투구 변수','파트너의 투구']:p.get_by_text(k,exact=True).click()
  p.fill('#pitch-partner-speed',os.getenv('SPEED','60'))
 if 'off' in name:
  for k in ['제구 설정 · 나와 파트너','파트너 제구']:p.get_by_text(k,exact=True).click()
  p.fill('#control-partner-rightCm',os.getenv('OFF','-13'))
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 if name.startswith('video'):p.evaluate((d.parent/'live4.py').read_text().split('capture="""')[1].split('"""')[0].split(' function inspect')[0]+'}')
 p.evaluate("""()=>{window.rows=[];window.keysLog=[];
 addEventListener('keydown',e=>keysLog.push([e.code,e.isTrusted,V06.snapshot.sim]));
 function sample(){let s=V06.snapshot;if(s.sim>0)rows.push([performance.now(),s.sim,s.accumulator,s.owner,s.p,s.stance.pocket,s.stance.eye,s.reflex]);requestAnimationFrame(sample)}sample()}""")
 p.click('#startBtn')
 wait=lambda e:p.wait_for_function(e,timeout=90000)
 if name.startswith('low'):p.keyboard.down('c')
 if name.startswith("jump"):p.keyboard.press('Space')
 wait('V06.trace.some(e=>e.type==="release")')
 rel=p.evaluate('V06.trace.find(e=>e.type==="release").t')
 if 'shift' in name:
  wait('V06.snapshot.sim>='+str(rel+int(name.split('shift')[-1])));p.keyboard.press('Shift')
 if name.startswith('shot'):p.screenshot(path=str(d/(name+'.png')))
 wait('V06.snapshot.sim>='+str(rel+1900))
 if name.startswith('low'):p.keyboard.up('c')
 if name in ['shot','jump'] or name.startswith('low'):p.screenshot(path=str(d/(name+'-end.png')))
 r=p.evaluate('()=>({rows,keysLog,trace:V06.trace.filter(e=>true)})');r['errors']=err
 t=r['rows'];wall=t[-1][0]-t[0][0];print(name,len(t),round((len(t)-1)*1000/wall,2),round((t[-1][1]-t[0][1])/wall,3),rel,r['keysLog'],[(e['type'],e['t']) for e in r['trace']][-9:],err[:1],flush=True)
 (d/(name+'.json')).write_text(json.dumps(r))
 if name.startswith('video'):p.evaluate('movieRec.stop()')
 p.close()
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 for name in sys.argv[1:]:run(b,name)
 b.close()
