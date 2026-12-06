from playwright.sync_api import sync_playwright
from pathlib import Path
import json
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://localhost:3002/game/v05-unified/');page.wait_for_function('window.Unified');page.locator('#startBtn').click();page.wait_for_function('running');page.keyboard.press('Escape')
 # Isolated contact-boundary fixture, not ordinary play evidence.
 result=page.evaluate('''()=>{Unified.resetForFixture();const f={p:{...queue[0].p,rpm:1000,ground:false},dt:.002,end:.5,arrival:.2,xyz:Float64Array.from(Array.from({length:251},(_,i)=>[0,1, -15.6-i*.04]).flat())};Unified.handoff(f,.02,false);return Legacy3DProbe.snapshot.loose}''');assert result['id']==1;page.locator('#resumeBtn').click();page.wait_for_timeout(3500);page.keyboard.press('Escape');out={'initial':result,'final':page.evaluate('Legacy3DProbe.snapshot.loose'),'events':page.evaluate('Unified.trace'),'errors':errors};print(json.dumps(out));Path('/workspace/scratch/unified-contact.json').write_text(json.dumps(out,indent=2));b.close()
