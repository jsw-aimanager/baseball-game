from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math
out={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);ctx=b.new_context(viewport={'width':960,'height':640},record_video_dir='/workspace/scratch/socket-recover-pulsed');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://localhost:3002/game/v05-unified/');page.wait_for_function('window.Unified');page.locator('#cfgBtn').click();page.locator('#session-seed').fill('12345');page.locator('#session-seed').dispatch_event('change');page.locator('#cfgBack').click();page.locator('#startBtn').click();page.wait_for_function('running');page.keyboard.press('a',delay=550);page.wait_for_function('!!Unified.loose',timeout=30000)
 try:
  for i in range(500):
   a=page.evaluate('({root:Legacy3DProbe.player.root.position.toArray(),ball:Legacy3DProbe.snapshot.loose})');ball=a['ball'];assert ball and not ball['owner'],a;dx=ball['p'][0]-a['root'][0];dz=ball['p'][2]-a['root'][2];distance=math.hypot(dx,dz)
   if distance<.45 and ball['phase']=='rest':
    out['rest']=ball;out['approachDistance']=distance;page.keyboard.press('e')
    try:page.wait_for_function("stage==='held'&&!Unified.loose",timeout=1200);out['picked']=True;break
    except:pass
   key=('d' if dx>0 else 'a') if abs(dx)>abs(dz) else ('s' if dz>0 else 'w');page.keyboard.press(key,delay=min(70,max(15,distance*100)));page.wait_for_timeout(30)
  assert out.get('picked'),'pickup did not complete';page.mouse.down();page.wait_for_timeout(600);page.mouse.up();page.wait_for_function("stage==='throw'||stage==='finish'",timeout=10000);out['resent']=True
 except Exception as e:out['failure']=str(e)
 page.keyboard.press('Escape');out['trace']=page.evaluate('Unified.trace');out['snapshot']=page.evaluate('Legacy3DProbe.snapshot');out['errors']=errors;Path('/workspace/scratch/socket-recover-pulsed.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['trace','snapshot']}));ctx.close();b.close()
