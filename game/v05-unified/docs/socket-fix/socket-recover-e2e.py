from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);ctx=b.new_context(viewport={'width':960,'height':640},record_video_dir='/workspace/scratch/socket-recover-e2e');page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.goto('http://localhost:3002/game/v05-unified/');page.wait_for_function('window.Unified');page.locator('#startBtn').click();page.wait_for_function('running');page.keyboard.down('a');page.wait_for_timeout(550);page.keyboard.up('a');page.wait_for_function('!!Unified.loose',timeout=30000)
 try:
  for i in range(700):
   a=page.evaluate('({f:{x:Legacy3DProbe.player.root.position.x,z:-Legacy3DProbe.player.root.position.z},b:Legacy3DProbe.snapshot.loose,stage})')
   if not a['b']:raise RuntimeError('loose ball left before pickup')
   if a['b']['owner']:raise RuntimeError('partner recovered first')
   dx=a['b']['p'][0]-a['f']['x'];dz=a['b']['p'][2]+a['f']['z']
   for key,on in [('d',dx>.12),('a',dx<-.12),('s',dz>.12),('w',dz<-.12)]:
    (page.keyboard.down if on else page.keyboard.up)(key)
   if math.hypot(dx,dz)<.25 and a['b']['phase']=='rest':out['rest']=a['b'];break
   page.wait_for_timeout(50)
  for k in ['w','a','s','d']:page.keyboard.up(k)
  page.keyboard.press('e');page.wait_for_function("stage==='held'&&!Unified.loose",timeout=8000);out['picked']=True;page.mouse.down();page.wait_for_timeout(600);page.mouse.up();page.wait_for_function("stage==='throw'||stage==='finish'",timeout=10000);out['resent']=True
 except Exception as e:out['error']=str(e)
 for k in ['w','a','s','d']:page.keyboard.up(k)
 page.screenshot(path='/workspace/scratch/socket-recover-e2e.png');page.keyboard.press('Escape');out['trace']=page.evaluate('Unified.trace');out['snapshot']=page.evaluate('Legacy3DProbe.snapshot');out['errors']=errs;Path('/workspace/scratch/socket-recover-e2e.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));ctx.close();b.close()
