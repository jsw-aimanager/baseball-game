from pathlib import Path
from playwright.sync_api import sync_playwright
import json,math,hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v06/evidence';HTML=ROOT/'game/캐치볼-0.6.html'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);pg=b.new_page(viewport={'width':960,'height':640},offline=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)[:300]));pg.set_content(HTML.read_text());pg.wait_for_function('!!window.V06');pg.click('#startBtn');pg.wait_for_function("V06.trace.some(e=>e.type==='lock'&&e.locked)");checks={};pg.mouse.down(button='right');pg.mouse.up(button='right');checks['lock_after_focus_release']=pg.evaluate('V06.snapshot.locked');pg.evaluate('document.exitPointerLock()');pg.wait_for_function('!V06.snapshot.locked');pg.mouse.move(450,300);a=pg.evaluate('V06.snapshot.view');pg.mouse.move(480,330);c=pg.evaluate('V06.snapshot.view');checks['mouse_positive_delta']={k:c[k]-a[k] for k in ['yaw','pitch']};pg.mouse.move(450,300);a=pg.evaluate('V06.snapshot.view');checks['mouse_reverse_delta']={k:a[k]-c[k] for k in ['yaw','pitch']}
 paths=[]
 for key in ['w','a','s','d']:
  pg.wait_for_function('V06.snapshot.sim>=motion.at(-1).t');before=pg.evaluate('V06.snapshot');pg.keyboard.down(key);pg.wait_for_timeout(100);pg.keyboard.up(key);pg.wait_for_function('V06.snapshot.sim>=motion.at(-1).t');after=pg.evaluate('V06.snapshot');paths.append({'key':key,'before':before['feet'],'after':after['feet']})
 checks['WASD']=paths
 # Native key fallback turns the actual controller. No camera assignment.
 for _ in range(8):
  yaw=pg.evaluate('V06.snapshot.view.yaw');err=math.pi/2-yaw
  if abs(err)<.04:break
  key='ArrowRight' if err>0 else 'ArrowLeft';pg.keyboard.down(key);pg.wait_for_timeout(min(350,max(10,abs(err)/1.6*1000-25)));pg.keyboard.up(key)
 before=pg.evaluate('V06.snapshot');pg.keyboard.down('w');pg.wait_for_timeout(180);pg.keyboard.up('w');after=pg.evaluate('V06.snapshot');dx=after['feet']['x']-before['feet']['x'];dz=-(after['feet']['z']-before['feet']['z']);yaw=before['view']['yaw'];checks['turned_W']={'yaw':yaw,'world_delta':[dx,dz],'alignment':(dx*math.sin(yaw)-dz*math.cos(yaw))/max(1e-9,math.hypot(dx,dz))};pg.screenshot(path=str(OUT/'fps-turned-moved.png'))
 count=pg.evaluate("V06.trace.filter(e=>e.type==='parry').length");pg.keyboard.down('Shift');pg.wait_for_timeout(250);pg.keyboard.down('Shift');pg.keyboard.up('Shift');checks['one_parry_per_press']=pg.evaluate("V06.trace.filter(e=>e.type==='parry').length")-count
 pg.keyboard.press('Space');
 try:pg.wait_for_function('V06.camera.position.y>1.72',timeout=2500);checks['jump_eye_y']=pg.evaluate('V06.camera.position.y')
 except:checks['jump_eye_y']=None
 pg.keyboard.press('v');pg.wait_for_function('V06.camera.layers.mask===3');checks['inspect_layers']=pg.evaluate('V06.camera.layers.mask');pg.keyboard.press('v');pg.wait_for_function('V06.camera.layers.mask===1');checks['first_person_layers']=pg.evaluate('V06.camera.layers.mask');pg.screenshot(path=str(OUT/'fps-returned.png'))
 pg.keyboard.down('w');pg.keyboard.press('Escape');f=pg.evaluate('V06.snapshot.feet');pg.keyboard.up('w');pg.keyboard.down('d');pg.wait_for_timeout(180);pg.keyboard.up('d');checks['paused_position_unchanged']=f==pg.evaluate('V06.snapshot.feet');pg.click('#pauseCfg');pg.get_by_text('나와 파트너의 투구 변수',exact=True).click();pg.get_by_text('나의 송구',exact=True).click();pg.fill('#pitch-player-rpm','2100');pg.click('#cfgBack');pg.click('#resumeBtn');pg.wait_for_function('V06.snapshot.locked');checks['resume_first_person_layers']=pg.evaluate('V06.camera.layers.mask');checks['resume_lock']=True;checks['resume_keys_cleared']=pg.evaluate('keys.size===0&&motion.at(-1).vx===0&&motion.at(-1).vz===0');pg.wait_for_function('V06.snapshot.sim>=motion.at(-1).t');pg.wait_for_timeout(250);a=pg.evaluate('V06.snapshot.feet');pg.wait_for_timeout(250);checks['no_stuck_key']=a==pg.evaluate('V06.snapshot.feet');checks['timing']=pg.evaluate('({gameTime:clock(),sim:V06.snapshot.sim,backlog:V06.snapshot.accumulator})')
 (OUT/'input.json').write_text(json.dumps({'html_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'checks':checks,'trace':pg.evaluate('V06.trace'),'errors':errors,'native_pointer_motion_verified':False},indent=2));print(json.dumps(checks),flush=True);b.close()
