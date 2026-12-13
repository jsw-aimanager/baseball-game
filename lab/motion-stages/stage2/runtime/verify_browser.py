from pathlib import Path
import os,json
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE'),
  args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(offline=True,viewport={'width':1000,'height':730})
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 fixed=datetime(2026,12,11,tzinfo=timezone.utc)
 page.clock.install(time=fixed)
 page.clock.pause_at(fixed+timedelta(milliseconds=100))
 page.goto((p/'캐치볼-모션-이동-실시간검사.html').as_uri())
 if os.getenv('CASE')=='continuous':
  page.locator('#candidate').select_option('continuous')
 page.clock.run_for(200)
 assert not errors,errors
 page.keyboard.down('KeyW')
 page.clock.run_for(560)
 for _ in range(4): page.keyboard.press('ArrowRight')
 page.clock.run_for(1000)
 page.screenshot(path=str(p/('side-'+os.getenv('CASE','independent')+'.png')))
 page.clock.run_for(1300)
 page.keyboard.up('KeyW')
 for _ in range(15):page.keyboard.press('ArrowRight')
 page.clock.run_for(4200 if os.getenv('CASE')=='continuous' else 2700)
 t=page.evaluate('probeTrace()')
 assert {'idle','start','walk','stop','turn'}.issubset({x['phase'] for x in t})
 assert t[-1]['accepted']==1
 assert max(x['accepted'] for x in t[:120])==0
 page.keyboard.press('Digit2')
 page.clock.run_for(33)
 page.screenshot(path=str(p/('eye-'+os.getenv('CASE','independent')+'.png')))
 assert not errors,errors
 print(json.dumps({'ticks':len(t),'turns':t[-1]['accepted'],'max_drift_mm':max(x['drift'] for x in t)*1000,
                   'max_root_mm':max(x['moved'] for x in t)*1000,
                   'transitions':[x['transition'] for x in t if x['transition']]},indent=2))
 b.close()
