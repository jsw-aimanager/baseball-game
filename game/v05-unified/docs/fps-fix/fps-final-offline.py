from pathlib import Path
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']);page=b.new_page(offline=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(Path('/workspace/baseball-game/game/캐치볼-0.5-FPS시점수정.html').read_text());page.wait_for_function('window.Unified');page.locator('#startBtn').click();page.wait_for_function('running');page.keyboard.press('Escape');a=page.evaluate('clock()');page.wait_for_timeout(100);assert page.evaluate('clock()')==a;assert not errors,errors;out={'offline':True,'started':True,'pauseStable':True,'errors':errors};Path('/workspace/scratch/fps-final-offline.json').write_text(json.dumps(out));print(out);b.close()
