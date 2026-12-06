from pathlib import Path
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);page=b.new_page(offline=True);page.set_content(Path('/workspace/baseball-game/game/캐치볼-0.5-FPS시점수정.html').read_text());page.wait_for_function('window.Unified');r=page.evaluate('''()=>{Unified.resetForFixture();running=true;stage='throw';outgoing={p:{...queue[0].p},dt:.002,end:.008,arrival:1,contact:[0,1,0],xyz:Float64Array.from([1.8,1,1,1.95,1,.98,2,1,.96,1.95,1,.94,1.8,1,.92])};Unified.preContact(releaseAt+10);return {snapshot:Legacy3DProbe.snapshot.loose,trace:Unified.trace}}''');assert any(e['type']=='first-wall-handoff' for e in r['trace']);assert r['snapshot']['v'][0]<0;Path('/workspace/scratch/wall-handoff5.json').write_text(json.dumps(r,indent=2));print('handoff before obsolete ±2m rebound; unreflected velocity preserved');b.close()
