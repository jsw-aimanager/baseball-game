from playwright.sync_api import sync_playwright
from pathlib import Path
import json,time
out={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);ctx=b.new_context(viewport={'width':960,'height':640},record_video_dir='/workspace/scratch/fps-final-return16');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(e.stack));page.goto('http://localhost:3002/game/v05-unified/');page.wait_for_function('window.Unified');
 page.locator('#cfgBtn').click();page.locator('#distanceNumber').fill('16');page.locator('#distanceNumber').dispatch_event('change');
 page.locator('summary').first.click() if False else None
 page.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
 for who in ['player','partner']:
  page.locator('#pitch-'+who+'-speed').fill('64.8' if who=='partner' else '100');page.locator('#pitch-'+who+'-speed').dispatch_event('change');page.locator('#pitch-'+who+'-rpm').fill('1080');page.locator('#pitch-'+who+'-rpm').dispatch_event('change')
 page.locator('#session-seed').fill('12345');page.locator('#session-seed').dispatch_event('change');page.locator('#cfgBack').click();box=page.locator('#startBtn').bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2;page.locator('#startBtn').click();page.wait_for_function("running&&menuState==='play'");x+=.23/.003;y+=.62/.0025;page.mouse.move(x,y);page.wait_for_timeout(100);out['inputAngle']=page.evaluate('({cameraYaw,cameraLookTarget,under:document.elementFromPoint(480,400)?.outerHTML.slice(0,150)})')
 for i in range(90):
  page.wait_for_timeout(60);st=page.evaluate('({stage,remaining:active?releaseAt+active.arrival*1000-clock():99999,released})');
  if st['stage'] in ['held','transfer','miss']:break
  if st['released'] and 80<st['remaining']<350:
   x+=1;page.mouse.move(x,y);page.keyboard.press('Shift')
 out['receive']=page.evaluate('Legacy3DProbe.snapshot');page.screenshot(path='/workspace/scratch/fps-final-return16.png')
 if out['receive']['stage'] in ['held','transfer']:
  page.wait_for_function("stage==='held'");angles=page.evaluate('({yaw:cameraYaw,look:cameraLookTarget})');x-=angles['yaw']/.003;y-=angles['look']/.0025;page.mouse.move(x,y);page.wait_for_timeout(250);out['returnAim']=page.evaluate('({cameraYaw,cameraLookTarget})');page.mouse.down();page.wait_for_timeout(600);page.mouse.up();page.wait_for_timeout(2500);out['return']=page.evaluate('({stage,partnerCaught,returnResolved,tries,returns})')
 page.keyboard.press('Escape');out['trace']=page.evaluate('Unified.trace');out['errors']=errors;Path('/workspace/scratch/fps-final-return16.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));ctx.close();b.close()
