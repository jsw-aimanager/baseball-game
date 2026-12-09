from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
from pathlib import Path
import json,hashlib,os,math
ROOT=Path(__file__).resolve().parents[3];OUT=Path(os.getenv('CB_TEST_OUT',str(ROOT/'game/v072/evidence')));OUT.mkdir(parents=True,exist_ok=True);HTML=Path(os.getenv('CB_TEST_HTML',str(ROOT/'game/캐치볼-0.7.2.html')));source=HTML.read_text()
# Controlled initial state only. All subsequent ball motion uses the unchanged kernel.
needle='function step(h){sim+=h*1000;ticks++;'
fixture="""window.__applyCase=()=>{if(window.__case&&!window.__case.applied){const c=window.__case;c.applied=true;ball.owner=null;ball.phase=c.phase||'flight';ball.p.fromArray(c.p);ball.prev=ball.p.clone();ball.v.fromArray(c.v);ball.w=[0,0,0];ball.q=[0,0,0,1];ball.params={...settings('partner'),speed:36,rpm:0,wind:[0,0,0],seam:.001};ball.lastThrower=c.side==='partner'?'player':'partner';ball.releaseTick=-1000;ball.releasedAt=sim;window.__initial={p:arr(ball.p),v:arr(ball.v),radius:ReflexCatch.POCKET_RADIUS};}};if(!window.__case?.withShift)window.__applyCase();window.__samples?.push({t:sim,p:arr(ball.p),pocket:arr(wp(player.pocket)),owner:ball.owner,feet:feet(sim),camera:arr(eye6())});"""
assert source.count(needle)==1;instrumented=source.replace(needle,needle+fixture).replace('renderer.shadowMap.enabled=true','renderer.shadowMap.enabled=false').replace('renderer.setSize(innerWidth,innerHeight,false)','renderer.setSize(320,240,false)')
results=[];low_case=None
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch())
 for mode in os.getenv('CATCHBALL_CASES','direct,offset-none,offset-shift,early,late,far,outside-view,ground-player,ground-partner,low-direct,bounce-player,bounce-partner,ground-far,low-standing,travel-zero,window-zero,pickup-glove,pickup-bare').split(','):
  pg=b.new_page(viewport={'width':640,'height':480},offline=True,**({'record_video_dir':str(OUT/'video'),'record_video_size':{'width':640,'height':480}} if os.getenv('CATCHBALL_RECORD')=='1' else {}));errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(instrumented);pg.wait_for_function('!!window.V06');
  if mode in ['travel-zero','window-zero']:
   pg.click('#cfgBtn');pg.get_by_text('개발용 Shift 손 이동 조절',exact=True).click();pg.fill('#parry-correction-cm','0' if mode=='travel-zero' else '35');pg.fill('#parry-window-ms','0' if mode=='window-zero' else '240');pg.locator('#parry-window-ms').press('Tab');pg.click('#cfgBack')
  pg.click('#startBtn');pg.wait_for_timeout(1200);pg.evaluate('document.exitPointerLock()');pg.wait_for_function('V06.snapshot.sim>1000')
  side='partner' if mode in ['ground-partner','bounce-partner','ground-far'] else 'player'
  if mode.startswith('pickup'):
   at=pg.evaluate('V06.player.root.position.toArray()');case={'side':'player','p':[at[0]+.02,.0366,at[2]-.8],'v':[0,0,0],'phase':'rolling'}
  elif mode.startswith(('ground','bounce')) or mode in ['low-direct','low-standing']:
   if side=='player':pg.keyboard.down('c');pg.wait_for_function('V06.snapshot.stance.low>.99')
   at=pg.evaluate('(side)=>V06[side].root.position.toArray()',side);facing=1 if side=='partner' else -1;pos=[at[0]+.02,.0366,at[2]+facing*1.8];vel=[0,0,-facing*4];case={'side':side,'p':pos,'v':vel,'phase':'rolling'}
   if mode.startswith('bounce'):case['p'][1]=.35;case['v'][1]=-.5;case['phase']='flight'
   if mode=='ground-far':case['p'][0]+=4;case['v'][2]*=5
   if mode in ['low-direct','low-standing']:
    pocket=pg.evaluate('V06.snapshot.stance.pocket');normal=pg.evaluate('V06.player.normal().toArray()');case={'side':side,'p':[pocket[i]+normal[i]*.35 for i in range(3)],'v':[-v*4 for v in normal],'phase':'flight'}
   if mode=='low-direct':low_case=json.loads(json.dumps(case))
   if mode=='low-standing' and low_case:case=json.loads(json.dumps(low_case))
   if mode=='low-standing':pg.keyboard.up('c');pg.wait_for_function('V06.snapshot.stance.low<.01')
  else:
   pocket=pg.evaluate('V06.snapshot.stance.pocket');normal=pg.evaluate('V06.player.normal().toArray()');d=1.8 if mode=='early' else -.18 if mode=='late' else .4 if (mode.startswith('offset-') or mode in ['travel-zero','window-zero']) else .5;speed=2 if (mode.startswith('offset-') or mode in ['travel-zero','window-zero']) else 4;offset=0 if mode=='direct' else .7 if mode=='far' else .13;case={'side':side,'p':[pocket[i]+normal[i]*d+(offset if i==0 else 0) for i in range(3)],'v':[-v*speed for v in normal]}
  if mode=='outside-view':
   case={'side':'player','p':[pocket[0]+.27,pocket[1],pocket[2]+.42],'v':[-1,0,-2]}
  # Start controlled ball fixture synchronously at the real Shift key event.
  # This avoids host automation delay consuming its short physical arrival window.
  case['withShift']=mode in ['offset-shift','early','late','far','outside-view','travel-zero','window-zero']
  pg.evaluate('(c)=>{window.__samples=[];window.__case=c;window.addEventListener("keydown",e=>{if(e.code.startsWith("Shift"))window.__applyCase?.()},true)}',case)
  if case['withShift']:pg.keyboard.press('Shift')
  pg.wait_for_function('__case.applied')
  if mode.startswith('pickup'):pg.keyboard.press('q' if mode=='pickup-bare' else 'e')
  pg.wait_for_timeout(1500)
  hold=None
  if mode in ['direct','ground-player'] and pg.evaluate("V06.snapshot.owner==='player'"):
   pg.keyboard.down('ArrowRight');pg.wait_for_timeout(400);pg.keyboard.up('ArrowRight');pg.keyboard.down('w');pg.wait_for_timeout(500);pg.keyboard.up('w');pg.wait_for_timeout(100)
   hold=pg.evaluate("({owner:V06.snapshot.owner,attachment:V06.snapshot.attachment,armDistance:V06.player.pocket.getWorldPosition(V06.camera.position.clone()).distanceTo(V06.player.bones.chest.getWorldPosition(V06.camera.position.clone()))})")
  state=pg.evaluate('V06.snapshot');trace=pg.evaluate('V06.trace');samples=pg.evaluate('__samples');result={'mode':mode,'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'hold_check':hold,'fixture':case,'initial':pg.evaluate('__initial'),'state':state,'trace':trace,'samples':samples,'errors':errors};(OUT/f'{mode}.json').write_text(json.dumps(result));pg.screenshot(path=str(OUT/f'{mode}.png'));pg.keyboard.press('v');pg.screenshot(path=str(OUT/f'{mode}-side.png'));results.append({'mode':mode,'owner':state['owner'],'parry':[e for e in trace if e['type']=='parry'],'errors':errors});print(results[-1],flush=True);video=pg.video;pg.close();video.save_as(str(OUT/f'{mode}.webm')) if video else None
 b.close()
(OUT/'core-summary.json').write_text(json.dumps(results,indent=2))

expected={'direct':'player','offset-none':None,'offset-shift':'player','early':None,'late':None,'far':None,'outside-view':None,'ground-player':'player','ground-partner':'partner','low-direct':'player','bounce-player':'player','bounce-partner':'partner','ground-far':None,'low-standing':None,'travel-zero':None,'window-zero':None,'pickup-glove':'player','pickup-bare':'player'}
for r in results:assert r['owner']==expected[r['mode']] and not r['errors'],r
for r in results:
 j=json.loads((OUT/(r['mode']+'.json')).read_text());assert j['initial']['radius']==j['state']['contactRadius']==.075
 if r['mode']=='outside-view':
  assert any(e['type']=='parry' and e.get('reason')=='outside-view' and not e['accepted'] for e in j['trace'])
 if r['mode']=='offset-shift':
  a=next(e for e in j['trace'] if e['type']=='parry');assert a['accepted'];contact=next(e for e in j['trace'] if e['type']=='pocket-contact' and e['side']=='player');assert math.dist(a['start'],contact['pocket'])>.04;assert all(abs(x['feet']['x'])<1e-7 and abs(x['feet']['z'])<1e-7 for x in j['samples'])

for r in results:
 j=json.loads((OUT/(r['mode']+'.json')).read_text())
 if j.get('hold_check'):assert j['hold_check']['owner']=='player' and j['hold_check']['attachment']=='glove' and j['hold_check']['armDistance']<.63,j['hold_check']
 if r['mode']=='offset-shift':
  a=[x for x in j['samples'] if x['t']%8==2];speeds=[math.dist(v['pocket'],u['pocket'])/((v['t']-u['t'])/1000) for u,v in zip(a,a[1:]) if v['t']>u['t'] and not v['owner']];assert max(speeds,default=0)<2.5,max(speeds,default=0)

for r in results:
 if r['mode'].startswith('bounce'):
  j=json.loads((OUT/(r['mode']+'.json')).read_text());g=next(e['t'] for e in j['trace'] if e['type']=='ground');c=next(e['t'] for e in j['trace'] if e['type']=='pocket-contact');assert g<c,(g,c)
