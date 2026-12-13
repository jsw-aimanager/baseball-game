"""Offline end-to-end inputs, no clock or ball overrides."""
from pathlib import Path
import sys,json
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'v0721/tests'))
from browser_setup import browser_launch
lab=D.parents[1]/'lab/Baseball-Aero-Lab-2.2.html'
game=D/'catchball-0.8.2.html'
out=D/'tmp';out.mkdir(exist_ok=True)
def open_file(file,w=1330,h=800):
 p=b.new_page(viewport={'width':w,'height':h},offline=True)
 p.set_default_timeout(50000)
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(file.resolve().as_uri())
 print(file.name,p.title(),errors,flush=True)
 return p
def runlab():
 p=open_file(lab);p.wait_for_function('!!window.flightLab')
 p.keyboard.press('Space');p.wait_for_function('!!flightLab.report().current')
 def read():return p.evaluate("""()=>{let {pinned,current,stale}=flightLab.report();return {p:current.end.p,v:current.end.v,w:current.end.w,model:current.air.sswMode,pinned:pinned?.end.p,stale,label:document.querySelector('#flightStats').innerText}}""")
 base=read();assert base['model']=='separation'
 p.click('#pinFlight')
 p.get_by_text('공기와 비교 조건',exact=True).click()
 rows={}
 for mode in ['legacy','recovery','first-hit','separation']:
  p.select_option('#sswMode',mode)
  p.click('#fire');r=read()
  assert r['pinned']==base['p'] and not r['stale'] and r['model']==mode,r
  rows[mode]=r
 assert len({str(r['p']) for r in rows.values()})==4
 p.select_option('#spinDecay','fixed');p.click('#fire');assert read()['p']!=base['p']
 p.click('#useSeams');p.click('#fire');assert '실밥력 제외' in read()['label']
 p.click('#useSeams');p.click('#clearFlight');assert read()['pinned'] is None
 p.click('#fireRegisteredFour');four=read();four['input']=p.evaluate('flightLab.report().current.input');p.click('#fireRegisteredTwo');two=read();two['input']=p.evaluate('flightLab.report().current.input')
 assert four['p']!=two['p']
 p.click('#sswInspect');desc=p.inner_text('#sswDescription');assert '후류 압력 회복' in desc,desc
 p.click('#openResearch');assert p.is_visible('#evidence082')
 p.select_option('#auditRPM','1800');angle=p.inner_text('#angles');assert '115.00°' in angle and '기본식' in angle
 p.locator('#angles').scroll_into_view_if_needed()
 p.screenshot(path=out/'evidence.png');p.click('#closeResearch')
 p.click('a[href="#gripWorkspace"]');p.click('#gripTwo');assert p.get_attribute('#gripTwo','aria-pressed')=='true'
 p.click('#gripFour');assert p.get_attribute('#gripFour','aria-pressed')=='true'
 p.click('#openCFD summary');p.wait_for_selector('#cfdCanvas canvas')
 p.select_option('#cfdMetric','speed');p.select_option('#cfdPlane','y');flow=p.inner_text('#cfdState');assert '삼각형' in flow,flow
 p.close()
 return dict(angle=angle,flow=flow,rows=rows,four=four,two=two,comparison=desc)
def runGame(mode):
 p=open_file(game,570,420);p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','8');p.fill('#session-seed','15')
 p.select_option('#shadow-mode','off');p.get_by_text('공력 비교 · 0.8.2',exact=True).click()
 p.select_option('#aero-model',mode);p.check('#aero-decay')
 p.locator('#aero-decay').scroll_into_view_if_needed();p.mouse.wheel(0,240);p.wait_for_timeout(300);p.screenshot(path=out/'settings.png')
 p.click('#cfgBack');p.mouse.move(285,210);p.click('#startBtn')
 p.wait_for_function("V06.trace.some(x=>x.type==='release')")
 p.wait_for_function("V06.snapshot.owner==='player'||V06.snapshot.sim>V06.trace.find(x=>x.type==='release').t+1100")
 caught=p.evaluate("V06.snapshot.owner==='player'")
 if caught:
  p.mouse.down();p.wait_for_timeout(850);p.mouse.up()
  p.wait_for_function("V06.trace.some(x=>x.type==='release'&&x.side==='player')")
  p.wait_for_function("V06.snapshot.returns>0||V06.snapshot.sim>V06.trace.find(x=>x.type==='release'&&x.side==='player').t+1300")
 r=p.evaluate("""()=>({returns:V06.snapshot.returns,release:V06.trace.filter(x=>x.type==='release'),events:V06.trace.filter(x=>['invalid-state','edge','catch','ground','worker-error'].includes(x.type)).map(x=>[x.type,x.t])})""")
 assert all(x['params']['sswMode']==mode and x['params']['spinDecay'] for x in r['release']),r
 print(mode,caught,r['returns'],r['events'],flush=True);p.close();return r
if __name__=='__main__':
 errors=[]
 with sync_playwright() as api:
  b=api.chromium.launch(**browser_launch())
  results={'browser':b.version,'errors':errors}
  try:
   for arg in sys.argv[1:] or ['lab','separation','recovery','first-hit']:
    results[arg]=runlab() if arg=='lab' else runGame(arg)
    (out/(arg+'.json')).write_text(json.dumps(results[arg],ensure_ascii=False,indent=1))
   assert not errors,errors
  finally:print('errors',errors);b.close()
