from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as api:
 browser=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-webgl'])
 page=browser.new_page(offline=True,viewport={'width':1280,'height':800})
 page.set_content(Path(__file__).with_name('캐치볼-0.2.html').read_text())
 page.locator('button').click()
 page.wait_for_function("released")
 def click_at_contact():
  # Locate a rendered pocket position using the same camera, then send browser mouse input.
  xy=page.evaluate("""()=>{const [x,y]=active.contact;return [w/2+focal*(1/eyeDepth-.22)*x,h*.47+focal*((1.65-y)/eyeDepth+.22*(y-1.53))]}""")
  page.mouse.move(*xy)
  page.wait_for_function("performance.now()>=releaseAt+1000*active.arrival-85")
  page.mouse.click(*xy)
 click_at_contact()
 page.wait_for_function("stage==='held'")
 first=page.evaluate("lastAiRelease")
 assert page.evaluate("caught.zone==='pocket'&&!rushed")
 page.mouse.click(640,375)
 page.wait_for_function("stage==='finish'")
 print(page.locator('#msg').inner_text(),flush=True)
 page.wait_for_function("(previous)=>released&&lastAiRelease>previous",arg=first)
 gap=page.evaluate("lastAiRelease")-first
 assert gap>=5000
 print(f'Live releases {gap:.1f} ms apart, queue {page.evaluate("queue.length")}',flush=True)
 browser.close()
