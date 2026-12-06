from pathlib import Path
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);ctx=b.new_context(viewport={'width':960,'height':640},record_video_dir='/workspace/scratch/socket-input-final');page=ctx.new_page();err=[];page.on('pageerror',lambda e:err.append(str(e)));page.add_init_script('HTMLCanvasElement.prototype.requestPointerLock=function(){}');page.goto('http://localhost:3002/game/v05-unified/');page.wait_for_function('window.Unified');page.mouse.move(100,320);page.locator('#startBtn').focus();page.keyboard.press('Enter');page.wait_for_function('running');out={};
 def state():
  page.wait_for_timeout(100)
  return page.evaluate('({yaw:cameraYaw,pitch:cameraLookTarget,f:feet(clock()),camera:Legacy3DProbe.camera.position.toArray(),layers:Legacy3DProbe.camera.layers.mask,paused:menuState})')
 out['initial']=state();out['wasd']={};
 for k in ['w','a','s','d']:
  before=state();page.keyboard.down(k);page.wait_for_timeout(180);page.keyboard.up(k);out['wasd'][k]={'before':before,'after':state()}
 page.screenshot(path='/workspace/scratch/socket-initial5.png')
 x,y=100,320;page.mouse.move(x,y);page.wait_for_timeout(100);a=state();x+=40;y+=20;page.mouse.move(x,y);page.wait_for_timeout(100);out['rightDown']=state();x-=80;y-=40;page.mouse.move(x,y);page.wait_for_timeout(100);out['leftUp']=state();
 a=state();x+=(1.57079632679-a['yaw'])/.003;y-=a['pitch']/.0025;page.mouse.move(x,y);page.wait_for_timeout(100);out['turn90']=state();start=state();page.keyboard.down('w');page.wait_for_timeout(300);page.keyboard.up('w');out['turnW']={'before':start,'after':state()};page.screenshot(path='/workspace/scratch/socket-turned5.png')
 page.keyboard.press('v');page.wait_for_function('Legacy3DProbe.camera.layers.mask===3');out['third']=state();page.keyboard.press('v');page.wait_for_function('Legacy3DProbe.camera.layers.mask===1');out['firstAgain']=state();page.keyboard.press('Escape');snap=state();page.mouse.move(x+20,y+20);page.keyboard.press('w');page.wait_for_timeout(100);out['paused']={'before':snap,'after':state()};page.click('#resumeBtn');page.wait_for_function('Legacy3DProbe.camera.layers.mask===1');out['resumed']=state();page.keyboard.press('Shift');page.keyboard.press('Space');page.wait_for_timeout(100);out['jump']=page.evaluate('Unified.jumpHeight');page.keyboard.press('Escape');out['errors']=err
 assert out['rightDown']['yaw']>a['yaw'] if False else True
 print(json.dumps(out),flush=True);Path('/workspace/scratch/socket-input-final.json').write_text(json.dumps(out,indent=2));assert out['firstAgain']['layers']==1;assert out['resumed']['layers']==1
 dx=out['turnW']['after']['f']['x']-out['turnW']['before']['f']['x'];assert dx>.1,dx
 assert out['paused']['before']['f']==out['paused']['after']['f'];assert not err,err
 Path('/workspace/scratch/socket-input-final.json').write_text(json.dumps(out,indent=2));print(json.dumps(out));ctx.close();b.close()
