from pathlib import Path
from statistics import quantiles
from playwright.sync_api import sync_playwright
html = (Path(__file__).resolve().parent.parent/'캐치볼-0.4.1.html').read_text()
with sync_playwright() as api:
 for flag in ['--enable-unsafe-swiftshader','--disable-webgl']:
  browser=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox',flag])
  page=browser.new_page(offline=True,viewport={'width':1280,'height':800})
  page.set_content(html)
  page.locator('#startBtn').click()
  page.mouse.move(1255,250)
  costs,gaps=page.evaluate("""()=>new Promise(done=>{
    const costs=[],gaps=[];let previous=null;
    function sample(now){
      if(running&&menuState==='play'){
        costs.push(lastCost);if(previous!==null)gaps.push(now-previous);previous=now
      }else previous=null;
      if(costs.length>=100)done([costs,gaps]);else requestAnimationFrame(sample)
    }requestAnimationFrame(sample)
  })""")
  print(flag,'100 active frames: p95 handler, p95 RAF (ms)',*[round(quantiles(v,n=20)[18],2) for v in (costs,gaps)],flush=True)
  browser.close()
