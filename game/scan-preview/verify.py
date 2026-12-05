from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
d=Path(__file__).resolve().parent
html=(d.parent/'캐치볼-0.3-OLB3-검사.html').read_text()
with sync_playwright() as api:
 for gpu in [False,True]:
  browser=api.chromium.launch(executable_path=str(d.parents[2]/'browsers/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--no-sandbox','--single-process','--no-zygote','--enable-unsafe-swiftshader' if gpu else '--disable-webgl'])
  page=browser.new_page(offline=True,viewport={'width':1280,'height':900})
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html);page.wait_for_function('queue.length===3')
  before=page.evaluate('JSON.stringify(queue.map(f=>[f.p,f.arrival,f.contact]))')
  page.locator('#scanEnabled').check();page.locator('#scanFollow').uncheck()
  page.wait_for_timeout(100)
  output=page.evaluate("""()=>{
   const p=ScanPreview.points,ctx=ScanPreview.context,data=ctx.getImageData(0,0,540,540).data;
   let red=0,hits=0,tested=0;
   for(let i=0;i<data.length;i+=4)if(data[i]>100&&data[i]>data[i+1]*1.5&&data[i]>data[i+2]*1.3)red++;
   for(let j=0;j<p.length;j+=131){const [x,y,z]=p[j];if(z>=-.10)continue;
    const px=Math.round(270+230*x),py=Math.round(270-230*y);let hit=false;
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const i=((py+dy)*540+px+dx)*4;if(data[i]>100&&data[i]>data[i+1]*1.5)hit=true}
    tested++;hits+=hit}
   return {red,hits,tested,renderMs:ScanPreview.renderMs}
  }""")
  assert output['red']>3000 and output['hits']==output['tested'],output
  assert before==page.evaluate('JSON.stringify(queue.map(f=>[f.p,f.arrival,f.contact]))')
  page.locator('#scanCanvas').screenshot(path='/tmp/olb3-inspection.png')
  original=page.locator('#scanCanvas').screenshot()
  page.locator('#scanYaw').fill('90');page.wait_for_timeout(80)
  assert original!=page.locator('#scanCanvas').screenshot()
  page.locator('#scanFollow').check();page.locator('#startBtn').click()
  page.wait_for_function('released')
  page.keyboard.press('Escape');page.wait_for_timeout(80)
  stopped=page.evaluate('JSON.stringify([clock(),ScanPreview.context.getImageData(0,0,540,540).data.filter((v,i)=>i%101===0)])')
  page.wait_for_timeout(250)
  assert stopped==page.evaluate('JSON.stringify([clock(),ScanPreview.context.getImageData(0,0,540,540).data.filter((v,i)=>i%101===0)])')
  assert not errors,errors
  print(gpu,output,flush=True)
  browser.close()
