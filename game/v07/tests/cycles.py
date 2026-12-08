from browser_setup import browser_launch
from playwright.sync_api import sync_playwright,TimeoutError
from pathlib import Path
import json,hashlib,os,platform
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v07/evidence';HTML=ROOT/'game/캐치볼-0.7.html'
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch())
 for distance in [8,16]:
  ctx=b.new_context(viewport={'width':960,'height':640},offline=True,**({'record_video_dir':str(OUT/'video'),'record_video_size':{'width':768,'height':512}} if os.getenv('CATCHBALL_RECORD')=='1' else {}));pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)[:400]));pg.set_content(HTML.read_text());pg.wait_for_function('!!window.V06');pg.click('#cfgBtn');pg.fill('#distanceNumber',str(distance));pg.fill('#session-seed','15');pg.locator('summary',has_text='나와 파트너의 투구 변수').click();pg.locator('summary',has_text='나의 송구').click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-partner-rpm','1800');pg.fill('#pitch-player-rpm','2000');pg.get_by_text('개발용 Shift 포구 조절',exact=True).click();pg.fill('#parry-correction-cm','5');pg.fill('#parry-window-ms','300');pg.locator('#parry-window-ms').press('Tab');assert pg.evaluate('V06.snapshot.parryTuning.windowMs')==300;pg.click('#parry-reset');assert pg.evaluate('V06.snapshot.parryTuning.correctionCm')==2.5;pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_function("V06.trace.some(e=>e.type==='lock'&&e.locked)");pg.evaluate('document.exitPointerLock()');pg.mouse.move(450,300);cursor=[450,300]
  def aim(yaw,pitch):
   for _ in range(4):
    v=pg.evaluate('V06.snapshot.view');dx=(yaw-v['yaw'])/.003;dy=(pitch-v['pitch'])/.0025
    if abs(dx)+abs(dy)<.7:break
    nx=max(8,min(952,cursor[0]+max(-220,min(220,dx))));ny=max(8,min(632,cursor[1]+max(-200,min(200,dy))));pg.mouse.move(nx,ny);cursor[:]=[nx,ny]
  checks=[]
  pg.wait_for_timeout(2400);assert not pg.evaluate("V06.trace.some(e=>e.type==='release')"),'G required before first release'
  before=pg.evaluate('V06.snapshot.stance.eye[1]');pg.keyboard.down('c');pg.wait_for_timeout(500);after=pg.evaluate('V06.snapshot.stance.eye[1]');assert after<before-.15,(before,after);pg.keyboard.up('c');pg.wait_for_timeout(400)
  count=pg.evaluate("V06.trace.filter(e=>e.type==='parry').length");pg.keyboard.down('ShiftLeft');pg.wait_for_timeout(300);pg.keyboard.down('ShiftLeft');pg.keyboard.down('ShiftRight');pg.wait_for_timeout(300);pg.keyboard.up('ShiftRight');pg.keyboard.up('ShiftLeft');assert pg.evaluate("V06.trace.filter(e=>e.type==='parry').length")==count+1
  pg.keyboard.press('Escape');pg.wait_for_timeout(100);pause=pg.evaluate('V06.snapshot.sim');pg.wait_for_timeout(180);assert pg.evaluate('V06.snapshot.sim')==pause;pg.click('#resumeBtn');pg.wait_for_timeout(100);pg.evaluate('document.exitPointerLock()');checks.append({'pauseResume':True,'gWait':True,'cEyeDrop':before-after,'heldBothShiftSinglePress':True,'shiftDefaults':pg.evaluate('V06.snapshot.parryTuning')});pg.keyboard.press('g');pg.keyboard.press('g');assert pg.evaluate('V06.snapshot.readiness.serial')==1;aim(.15,-.45 if distance==8 else .30);pg.keyboard.press('Shift');pg.screenshot(path=str(OUT/f'{distance}m-ready.png'))
  for cycle in range(1):
   pg.keyboard.press('g')
   # Read-only trajectory observer drives real mouse inputs. It never assigns ball,
   # ownership, camera or stage. This is scripted input evidence, not human skill.
   import time,math
   deadline=time.monotonic()+8;tracked=None
   while time.monotonic()<deadline:
    state=pg.evaluate('V06.snapshot')
    if state['owner']=='player':break
    releases=pg.evaluate("V06.trace.filter(e=>e.type==='release')")
    if state['owner'] is None and state['phase']=='flight' and state['v'][2]>0 and releases and releases[-1]['side']=='partner' and tracked!=releases[-1]['t']:
     predicted=pg.evaluate("""()=>{const s=V06.snapshot,p=V06.trace.filter(e=>e.type==='release').at(-1).params;let v={t:0,distance:0,p:s.p,v:s.v,q:s.q};for(let i=0;i<1000&&v.p[2]<-s.feet.z-.4;i++)v=V06.physics.step(v,.002,{...p,ground:false,angularVelocity:s.w});return v.p}""")
     yaw=math.asin(max(-.55,min(.55,(predicted[0]-state['feet']['x']-.16)/.55)));pitch=math.asin(max(-.5,min(.8,(1.38-predicted[1])/.55)))/.89;aim(yaw,max(-.6,min(1.1,pitch)));tracked=releases[-1]['t']
    pg.wait_for_timeout(40)
   if pg.evaluate("V06.snapshot.owner!=='player'"):checks.append({'cycle':cycle,'failure':'player catch did not occur'});break
   held=pg.evaluate('V06.snapshot');pg.wait_for_timeout(1100);checks.append({'cycle':cycle,'heldStable':pg.evaluate("V06.snapshot.owner==='player'"),'holdStart':held['sim'],'holdEnd':pg.evaluate('V06.snapshot.sim')});aim(0,.75);pg.screenshot(path=str(OUT/f'{distance}m-hold-{cycle}.png'));aim(0,-.055 if distance==8 else -.12)
   if cycle==0:pg.keyboard.press('v');pg.screenshot(path=str(OUT/f'{distance}m-side-ready.png'))
   pg.mouse.down();pg.wait_for_timeout(260 if distance==8 else 600);pg.mouse.up()
   try:pg.wait_for_function("V06.snapshot.phase==='flight'&&V06.trace.filter(e=>e.type==='release'&&e.side==='player').length>"+str(cycle),timeout=4000)
   except TimeoutError:checks.append({'cycle':cycle,'failure':'player release did not occur'});break
   aim(.15,-.45 if distance==8 else .30)
   if cycle==0:pg.screenshot(path=str(OUT/f'{distance}m-side-release.png'));pg.keyboard.press('v');pg.screenshot(path=str(OUT/f'{distance}m-first-person-flight.png'))
   try:pg.wait_for_function('V06.snapshot.returns>'+str(cycle),timeout=5000);checks.append({'cycle':cycle,'partnerCatch':True});pg.wait_for_timeout(2200);assert pg.evaluate("V06.trace.filter(e=>e.type==='release'&&e.side==='partner').length")==1;checks.append({'gRequiredAgain':True})
   except TimeoutError:checks.append({'cycle':cycle,'failure':'partner catch did not occur'});break
   aim(.15,-.45 if distance==8 else .30)
  result={'environment':{'os':platform.platform(),'browser':b.version,'renderer':pg.evaluate("()=>{let gl=document.getElementById('legacy3d').getContext('webgl2');let e=gl.getExtension('WEBGL_debug_renderer_info');return e?gl.getParameter(e.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)}")},'seed':15,'html_sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'distance':distance,'inputMode':'actual keyboard/mouse; actual lock event then unlocked CDP fallback','checks':checks,'state':pg.evaluate('V06.snapshot'),'trace':pg.evaluate('V06.trace'),'errors':errors};(OUT/f'cycles-{distance}m.json').write_text(json.dumps(result,indent=2));video=pg.video;pg.close();ctx.close();video.save_as(str(OUT/f'cycles-{distance}m.webm')) if video else None;print(distance,checks,flush=True)
 b.close()
