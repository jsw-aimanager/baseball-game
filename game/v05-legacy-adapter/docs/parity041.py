from playwright.sync_api import sync_playwright
from pathlib import Path
import json
results={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 for key,url in [('original','http://localhost:3002/game/캐치볼-0.4.1.html'),('adapter','http://localhost:3002/game/v05-legacy-adapter/')]:
  page=b.new_page(viewport={'width':960,'height':640});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.goto(url);page.wait_for_function('queue.length===3');page.click('#startBtn');page.keyboard.press('Escape');
  # Match fixed source settings/seed, independent of random startup queues and rendering.
  r=page.evaluate('''()=>{const settings={speed:100,rpm:1800,axis:7,gyro:10,phase:180,rx:-.28,ry:1.72,extension:1.25,drag:.34,seam:.07,distance:17.19};const p=pitchConditions(12345,1,false,false,settings);p.seamExperiment=false;const f=prepare(p);const flight=[0,.1,.2,.4,.6].map(t=>position(f,t));const pose={x:0,y:1.4,z:0,body:0,roll:0,normal:[0,0,1],open:1};const contact=receive({contact:[.02,1.4,0],incoming:[0,0,1]},pose);const assist=CatchAssist.plan({time:30,pocket:{...pose},ball:[.16,1.4,4],target:[.16,1.4,0],arrival:230,lastGazeMove:20,scooping:false});return {p,flight,contact,assist,samples:[50,100,200].map(t=>CatchAssist.sample(assist,t)),power:[0,250,500,1000].map(throwStrength)}}''');r['errors']=errs;results[key]=r;page.screenshot(path='/workspace/scratch/041-'+key+'.png');page.close()
 assert results['original']==results['adapter'],results
 b.close()
Path('/workspace/scratch/parity041.json').write_text(json.dumps(results,indent=2));print('Identical deterministic 041 prepare/position/receive/assist/charge results; 3D adapter detached from controller')
