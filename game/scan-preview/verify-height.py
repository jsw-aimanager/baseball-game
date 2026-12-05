from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
with sync_playwright() as api:
 b=api.chromium.launch(executable_path=str(d.parents[2]/'browsers/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--no-sandbox','--single-process','--no-zygote'])
 p=b.new_page(offline=True,viewport={'width':1280,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content((d.parent/'캐치볼-0.3-OLB3-돌출실험.html').read_text());p.wait_for_function('queue.length===3')
 initial=p.evaluate('JSON.stringify(queue)')
 p.locator('summary').filter(has_text='돌출·공력').click()
 for height,on in [('0',True),('0.7874',True),('0.7874',False)]:
  p.locator('#heightChoice').select_option(height);p.locator('#heightForce').set_checked(on)
  p.evaluate('HeightExperiment.last=null');p.locator('#heightRun').click()
  p.wait_for_function('HeightExperiment.last')
  r=p.evaluate('HeightExperiment.last');assert r['repeat'] and r['zeroVsOffM']==0 and r['integrationErrorM']<1e-5
  if height=='0' or not on:assert max(map(abs,r['deltaCm']))==0
  else:assert max(map(abs,r['deltaCm']))>.01
  assert p.evaluate('JSON.stringify(queue)')==initial
  print(r,flush=True)
 p.screenshot(path='/tmp/height-preview.png');assert not errors,errors;b.close()
