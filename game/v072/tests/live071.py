from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError
from browser_setup import browser_launch
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];HTML=ROOT/'game/캐치볼-0.7.2.html';OUT=ROOT/'game/v072/evidence';OUT.mkdir(exist_ok=True);rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch())
 for distance in [8,16]:
  pg=b.new_page(viewport={'width':640,'height':480},offline=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(HTML.read_text());pg.wait_for_function('!!V06');pg.click('#cfgBtn');pg.fill('#distanceNumber',str(distance));pg.fill('#session-seed','15');pg.get_by_text('나와 파트너의 투구 변수',exact=True).click();pg.get_by_text('나의 송구',exact=True).click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-partner-rpm','1800');pg.fill('#pitch-player-rpm','2000');pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_timeout(1400);pg.evaluate('document.exitPointerLock()');pg.mouse.move(320,240);pg.wait_for_function('V06.snapshot.sim>2400');pg.keyboard.press('g');pg.keyboard.press('g');pg.keyboard.down('g');pg.keyboard.down('g');pg.keyboard.up('g')
  pg.wait_for_function("V06.trace.some(e=>e.type==='release')",timeout=8000)
  if distance==16:
   pg.wait_for_function("V06.snapshot.phase==='flight'&&V06.snapshot.p[2]>-3&&V06.snapshot.p[2]<-.5",polling=1,timeout=6000);pg.keyboard.press('Shift')
  g_once=pg.evaluate("V06.trace.filter(e=>e.type==='release'&&e.side==='partner').length===1")
  result={'g_once':g_once,'distance':distance,'source_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'input':'fixed center view, real G/C/keyboard/mouse; no trajectory observer, no fixture'}
  try:
   pg.wait_for_function("V06.snapshot.owner==='player'",timeout=8000);result['direct']=True
   at=pg.evaluate('V06.snapshot.sim');pg.wait_for_function('(at)=>V06.snapshot.sim>at+1400',arg=at);result['held']=pg.evaluate("V06.snapshot.owner==='player'")
   pg.keyboard.press('Escape');paused=pg.evaluate('V06.snapshot.sim');pg.wait_for_timeout(250);result['pause']=pg.evaluate('V06.snapshot.sim')==paused;pg.click('#resumeBtn');pg.wait_for_timeout(250);result['resume']=pg.evaluate('V06.snapshot.sim')>paused;pg.evaluate('document.exitPointerLock()')
   pg.keyboard.down('ArrowUp');pg.wait_for_timeout(70 if distance==8 else 150);pg.keyboard.up('ArrowUp');pg.mouse.down();pg.wait_for_timeout(600);pg.mouse.up();pg.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='player')",timeout=6000)
   pg.wait_for_function('V06.snapshot.returns>0',timeout=8000);result['return']=True
  except TimeoutError:result['failure']='receive or return not completed'
  result['environment']=pg.evaluate('''()=>{const gl=document.querySelector('#legacy3d').getContext('webgl2'),ext=gl&&gl.getExtension('WEBGL_debug_renderer_info');return {userAgent:navigator.userAgent,renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unavailable',webgl:gl?gl.getParameter(gl.VERSION):'unavailable'}}''');result.update(state=pg.evaluate('V06.snapshot'),trace=pg.evaluate('V06.trace'),errors=errors);rows.append(result);pg.screenshot(path=str(OUT/f'live-{distance}m.png'));print(distance,{k:v for k,v in result.items() if k in ['direct','held','return','failure','errors']},flush=True);pg.close()
 b.close()
(OUT/'live071.json').write_text(json.dumps(rows,indent=2));assert all(r.get('g_once') and r.get('direct') and r.get('held') and r.get('return') and r.get('pause') and r.get('resume') and not r['errors'] for r in rows),rows
