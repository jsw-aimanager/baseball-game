"""Offline UI smoke for the exact standalone 0.6 build; writes only /tmp."""
from pathlib import Path
import hashlib,json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[3]
html=root/'game/캐치볼-0.6.html'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 context=browser.new_context(viewport={'width':640,'height':426},offline=True)
 page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html.read_text(encoding='utf-8'));page.wait_for_function('!!window.V06')
 page.click('#startBtn');page.wait_for_function("V06.trace.some(e=>e.type==='lock'&&e.locked)")
 start=page.evaluate('V06.snapshot');assert start['id']==1 and start['view']['yaw']==0 and start['view']['pitch']==0
 page.keyboard.press('Escape');page.wait_for_function("V06.trace.some(e=>e.type==='pause')")
 page.click('#resumeBtn');page.wait_for_function("V06.trace.some(e=>e.type==='resume')")
 resumed=page.evaluate('V06.snapshot');assert resumed['id']==1 and resumed['view']['pitch']==0
 assert not errors,errors
 result={'html_sha256':hashlib.sha256(html.read_bytes()).hexdigest(),'entry':'exact standalone bytes via set_content, offline Chromium/SwiftShader','start':start,'resume':resumed,'errors':errors,'limitations':['file:// policy and native locked mouse input not tested','Windows/Mac/120FPS not tested']}
 Path('/tmp/catchball-v06-release-smoke.json').write_text(json.dumps(result,indent=2))
 print(json.dumps({'start':'passed','pause_resume':'passed','errors':errors,'html_sha256':result['html_sha256']}));browser.close()
