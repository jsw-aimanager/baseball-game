from playwright.sync_api import sync_playwright,TimeoutError
from pathlib import Path
import json,hashlib,os
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v06/evidence/glove-review';OUT.mkdir(exist_ok=True);HTML=ROOT/'game/캐치볼-0.6.html'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 for mode in ['none','early','t12','t10','t9','t8','t7','t6','t5','t4','central']:
  distance=16
  ctx=b.new_context(viewport={'width':640,'height':426},offline=True);pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)[:400]));pg.set_content(HTML.read_text());pg.wait_for_function('!!window.V06');pg.click('#cfgBtn');pg.fill('#distanceNumber',str(distance));pg.fill('#session-seed','15');pg.locator('summary',has_text='나와 파트너의 투구 변수').click();pg.locator('summary',has_text='나의 송구').click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-partner-rpm','1800');pg.fill('#pitch-player-rpm','2000');pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_function("V06.trace.some(e=>e.type==='lock'&&e.locked)");pg.evaluate('document.exitPointerLock()');pg.mouse.move(320,210);cursor=[320,210]
  def aim(yaw,pitch):
   for _ in range(4):
    v=pg.evaluate('V06.snapshot.view');dx=(yaw-v['yaw'])/.003;dy=(pitch-v['pitch'])/.0025
    if abs(dx)+abs(dy)<.7:break
    nx=max(8,min(632,cursor[0]+max(-220,min(220,dx))));ny=max(8,min(418,cursor[1]+max(-200,min(200,dy))));pg.mouse.move(nx,ny);cursor[:]=[nx,ny]
  pg.evaluate("""()=>{window.proximity=[];const r=V06.player,close=r.closeGlove;r.closeGlove=(...args)=>{close(...args);const s=V06.snapshot;if(s.phase!=='flight')return;const at=r.pocket.getWorldPosition(r.root.position.clone()),bp=at.clone().fromArray(s.p),n=r.normal(),p=V06.trace.filter(e=>e.type==='parry').at(-1);proximity.push({t:s.sim,dist:bp.distanceTo(at),dot:n.dot(n.clone().fromArray(s.v)),p:s.p,pocket:at.toArray(),parryAge:p?s.sim-p.t:null})}}""")
  aim(.15,.30) if mode=='central' else aim(.46,.18)
  if mode.startswith('t'):
   pg.wait_for_function("V06.snapshot.phase==='flight'&&V06.snapshot.p[2]>-"+mode[1]+"&&V06.snapshot.v[2]>0",timeout=7000)
   pg.wait_for_timeout(0)
  if mode.startswith('t') or mode=='early':pg.keyboard.press('Shift');
  try:pg.wait_for_function("V06.snapshot.owner==='player'",timeout=6500)
  except TimeoutError:pass
  trace=pg.evaluate('V06.trace');catches=[e for e in trace if e['type'] in ['catch','edge'] and e.get('side')=='player'];parries=[e for e in trace if e['type']=='parry'];result={'mode':mode,'html_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'state':pg.evaluate('V06.snapshot'),'parry_to_catch_ms':catches[0]['t']-parries[-1]['t'] if catches and parries else None,'proximity':pg.evaluate('proximity'),'trace':trace,'errors':errors};(OUT/f'parry-sweep-{mode}.json').write_text(json.dumps(result,indent=2));pg.close();ctx.close();print(mode,result['state']['owner'],result['parry_to_catch_ms'],flush=True)
 b.close()
