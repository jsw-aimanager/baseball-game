from playwright.sync_api import sync_playwright
from pathlib import Path
import json,sys
D=int(sys.argv[1]);side='side' in sys.argv;tag=f'socket-{D}'+('-side' if side else '-fps');out={'distance':D,'inspect':side,'inputMode':'CDP pointer lock disabled in test only; production unchanged'};folder=Path('/workspace/scratch')/tag;folder.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);ctx=b.new_context(offline=True,viewport={'width':960,'height':640},record_video_dir=str(folder));page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(e.stack));page.add_init_script('HTMLCanvasElement.prototype.requestPointerLock=function(){}');page.set_content(Path('/workspace/baseball-game/game/캐치볼-0.5-손소켓수정.html').read_text());page.wait_for_function('window.Unified');page.locator('#cfgBtn').click();page.locator('#distanceNumber').fill(str(D));page.locator('#distanceNumber').dispatch_event('change');page.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
 for who in ['player','partner']:
  for key,val in [('speed','64.8' if who=='partner' else '100'),('rpm','1080')]:page.locator('#pitch-'+who+'-'+key).fill(val);page.locator('#pitch-'+who+'-'+key).dispatch_event('change')
 page.locator('#session-seed').fill('12345');page.locator('#session-seed').dispatch_event('change');page.locator('#cfgBack').click();box=page.locator('#startBtn').bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2;page.locator('#startBtn').click();page.wait_for_function("running&&menuState==='play'");page.evaluate("window.framesRead=[];function observe(){const r=Legacy3DProbe.player,g=r.grip.getWorldPosition(r.root.position.clone()),f=stage==='throw'?outgoing:null;framesRead.push({t:clock(),stage,releaseAt,phase:(clock()-releaseAt+546)/1050,root:r.root.position.toArray(),grip:g.toArray(),ball:f?position(f,Math.max(0,(clock()-releaseAt)/1000)).map((v,i)=>i===0?-v:i===2?v-targetDistance:v):null});if(framesRead.length>400)framesRead.shift();requestAnimationFrame(observe)}requestAnimationFrame(observe)")
 yaw,look=(.23,.62) if D==16 else (-.20,.50);x+=yaw/.003;y+=look/.0025;page.mouse.move(x,y);out['aim']=page.evaluate('({cameraYaw,cameraLookTarget,fov:Number(fov.value)})')
 for i in range(160):
  page.wait_for_timeout(20);st=page.evaluate('({stage,remaining:active?releaseAt+active.arrival*1000-clock():99999,released})')
  if st['stage'] in ['held','transfer','miss']:break
  if st['released'] and 100<st['remaining']<280:x+=.1;page.mouse.move(x,y);page.keyboard.press('Shift')
 out['received']=page.evaluate("stage==='held'||stage==='transfer'")
 if out['received']:
  page.wait_for_function("stage==='held'");angles=page.evaluate('({yaw:cameraYaw,look:cameraLookTarget})');x-=angles['yaw']/.003;y-=angles['look']/.0025;page.mouse.move(x,y);page.wait_for_timeout(200)
  if side:page.keyboard.press('v')
  page.mouse.down();page.wait_for_timeout(200 if D==8 else 600);page.mouse.up();page.wait_for_function("stage==='windup'||stage==='throw'");page.screenshot(path=str(folder/'before.png'));page.wait_for_function("stage==='throw'");page.screenshot(path=str(folder/'release.png'));page.wait_for_timeout(80);page.screenshot(path=str(folder/'after.png'));page.wait_for_timeout(1800);out['result']=page.evaluate('({stage,returns,tries,partnerCaught,returnResolved})')
 out['frames']=page.evaluate('framesRead');out['trace']=page.evaluate('Unified.trace');out['errors']=errors;page.keyboard.press('Escape');Path(str(folder)+'.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['frames','trace']}));print('releases',[(e['side'],e['socketError']) for e in out['trace'] if e['type']=='release']);ctx.close();b.close()
