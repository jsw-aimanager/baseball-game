import os
from browser_setup import browser_launch
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, math, hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v07/evidence';events=[]
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch());pg=b.new_page(viewport={'width':960,'height':640},offline=True,**({'record_video_dir':str(OUT/'video'),'record_video_size':{'width':768,'height':512}} if os.getenv('CATCHBALL_RECORD')=='1' else {}));errors=[];pg.on('pageerror',lambda e:errors.append(str(e)[:300]));pg.set_content((ROOT/'game/캐치볼-0.7.html').read_text());pg.wait_for_function('!!window.V06');pg.click('#cfgBtn');pg.fill('#distanceNumber','16');pg.fill('#session-seed','15');pg.get_by_text('나와 파트너의 투구 변수',exact=True).click();pg.get_by_text('나의 송구',exact=True).click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-player-rpm','2000');pg.fill('#pitch-partner-rpm','1800');pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_function("V06.trace.some(e=>e.type==='lock'&&e.locked)");pg.evaluate('document.exitPointerLock()');pg.mouse.move(480,320);pg.keyboard.press('g');pg.wait_for_function("V06.trace.some(e=>e.type==='prepare'&&e.side==='partner')");pg.keyboard.down('a');pg.wait_for_timeout(650);pg.keyboard.up('a')
 # Deliberately let the ball miss, bounce, hit the wall and stop. No state placement.
 pg.wait_for_function("V06.snapshot.phase==='rest'",timeout=25000);events.append({'rest':pg.evaluate('V06.snapshot')});pg.screenshot(path=str(OUT/'miss-rest.png'))
 def turn_to(target,pitch=0):
  for _ in range(8):
   s=pg.evaluate('V06.snapshot');err=math.atan2(math.sin(target-s['view']['yaw']),math.cos(target-s['view']['yaw']))
   if abs(err)<.04:break
   key='ArrowRight' if err>0 else 'ArrowLeft';pg.keyboard.down(key);pg.wait_for_timeout(min(400,max(10,abs(err)/1.6*1000-35)));pg.keyboard.up(key)
  for _ in range(8):
   s=pg.evaluate('V06.snapshot');e=pitch-s['view']['pitch']
   if abs(e)<.03:break
   key='ArrowDown' if e>0 else 'ArrowUp';pg.keyboard.down(key);pg.wait_for_timeout(min(250,max(10,abs(e)/.8*1000-25)));pg.keyboard.up(key)
 for i in range(18):
  s=pg.evaluate('V06.snapshot');px,pz=s['feet']['x'],-s['feet']['z'];dx,dz=s['p'][0]-px,s['p'][2]-pz;distance=math.hypot(dx,dz)
  if distance<1.05:break
  turn_to(math.atan2(dx,-dz));pg.keyboard.down('w');pg.wait_for_timeout(min(500,max(20,(distance-.85)/2.4*1000-60)));pg.keyboard.up('w')
 s=pg.evaluate('V06.snapshot');turn_to(math.atan2(s['p'][0]-s['feet']['x'],-s['p'][2]-s['feet']['z']),1.3);events.append({'beforePickup':pg.evaluate('V06.snapshot')});pg.keyboard.press('q');pg.wait_for_timeout(900);events.append({'duringPickup':pg.evaluate('({state:V06.snapshot,hand:V06.player.grip.getWorldPosition(V06.camera.position.clone()).toArray(),shoulder:V06.player.bones.Rupper_arm.getWorldPosition(V06.camera.position.clone()).toArray(),hips:V06.player.bones.hips.getWorldPosition(V06.camera.position.clone()).toArray()})')});pg.screenshot(path=str(OUT/'pickup-contact.png'));pg.wait_for_timeout(1700);events.append({'afterPickup':pg.evaluate('V06.snapshot')});pg.screenshot(path=str(OUT/'pickup.png'))
 if pg.evaluate("V06.snapshot.owner==='player'"):
  for mode in ['error','crash','delay','stale']:
   pg.evaluate('(m)=>V06.faultNext(m)',mode);pg.mouse.click(480,320);pg.wait_for_timeout(2900 if mode in ['delay','stale'] else 400);events.append({'fault':mode,'state':pg.evaluate('V06.snapshot')});before=pg.evaluate('V06.snapshot');pg.keyboard.down('w');pg.wait_for_timeout(90);pg.keyboard.up('w');pg.wait_for_function('V06.snapshot.sim>=motion.at(-1).t');moved=pg.evaluate('V06.snapshot');pg.keyboard.down('ArrowLeft');pg.wait_for_timeout(120);pg.keyboard.up('ArrowLeft');events.append({'faultInput':mode,'movement':moved['feet']!=before['feet'],'cameraYaw':pg.evaluate('V06.snapshot.view.yaw')});pg.keyboard.press('Escape');pg.wait_for_timeout(100);pg.click('#resumeBtn');pg.wait_for_timeout(100);pg.evaluate('document.exitPointerLock()')
  # Throw from the recovered location toward the partner; no target correction.
  turn_to(0,-.3);pg.mouse.down();pg.wait_for_timeout(850);pg.mouse.up();pg.wait_for_timeout(1600);events.append({'afterRethrow':pg.evaluate('V06.snapshot')});pg.screenshot(path=str(OUT/'pickup-rethrow.png'))
 (OUT/'recovery.json').write_text(json.dumps({'html_sha256':hashlib.sha256((ROOT/'game/캐치볼-0.7.html').read_bytes()).hexdigest(),'events':events,'trace':pg.evaluate('V06.trace'),'errors':errors},indent=2));print(json.dumps(events),flush=True);video=pg.video;pg.close();video.save_as(str(OUT/'recovery.webm')) if video else None;b.close()
