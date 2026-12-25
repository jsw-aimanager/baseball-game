"""Q public/local comparison using unchanged bytes and real Playwright input events."""
import argparse, hashlib, http.server, json, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright

p=argparse.ArgumentParser()
p.add_argument("--browser",required=True)
p.add_argument("--reference",type=Path,required=True)
p.add_argument("--output",type=Path,required=True)
a=p.parse_args()
raw=a.reference.read_bytes()
expected="17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98"
assert hashlib.sha256(raw).hexdigest()==expected
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8")
  self.end_headers();self.wfile.write(raw)
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
public="https://raw.githack.com/jsw-aimanager/baseball-game/0e56a729265e5ffed616433ae929bab1aaea7bd9/research/catch-audio-085/pickup/qa-fixed/Catchball-0.8.5-Q-audio-pause.html"
out={"referenceSha256":expected,"cases":[]}
def save():a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
def snap(page):
 return page.evaluate("""()=>{const s=window.V06?.snapshot;if(!s)return null;
 return {sim:s.sim,owner:s.owner,phase:s.phase,attachment:s.attachment,locked:s.locked,
 returns:s.returns,view:s.view,feet:s.feet,p:s.p,ready:s.readiness}}""")
with sync_playwright() as api:
 try:
  browser=api.chromium.launch(executable_path=a.browser,args=["--no-sandbox","--enable-unsafe-swiftshader","--use-angle=swiftshader"])
 except Exception as error:
  message=str(error)
  out["blockedStage"]="browser-launch-before-WebGL2"
  out["launchFailure"]=[line.strip() for line in message.splitlines() if "socket() failed" in line or "Operation not permitted" in line][:3]
  if not out["launchFailure"]:out["launchFailure"]=[message.splitlines()[0]]
  save();server.shutdown()
  raise SystemExit(2)
 out["browserVersion"]=browser.version
 page=browser.new_page()
 page.goto("about:blank")
 out["webgl2"]=page.evaluate("""()=>{const c=document.createElement('canvas'),g=c.getContext('webgl2');
 if(!g)return {available:false};const e=g.getExtension('WEBGL_debug_renderer_info');
 return {available:true,vendor:g.getParameter(g.VENDOR),renderer:g.getParameter(g.RENDERER),
 unmaskedVendor:e?g.getParameter(e.UNMASKED_VENDOR_WEBGL):null,
 unmaskedRenderer:e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):null}}""")
 page.close();save()
 if out["webgl2"]["available"]:
  for label,url in [("local","http://127.0.0.1:"+str(server.server_port)+"/Q.html"),("public",public)]:
   for distance in [8,16]:
    row={"source":label,"distance":distance,"errors":[],"observations":[]}
    out["cases"].append(row);save()
    page=browser.new_page(viewport={"width":570,"height":420})
    page.on("pageerror",lambda e,r=row:r["errors"].append(str(e)))
    try:
     response=page.goto(url,wait_until="load",timeout=60000)
     if page.get_by_role("button",name="Open the page",exact=True).count():
      with page.expect_navigation() as navigation:
       page.get_by_role("button",name="Open the page",exact=True).click()
      response=navigation.value
     row["documentSha256"]=hashlib.sha256(response.body()).hexdigest()
     row["sameBytes"]=row["documentSha256"]==expected
     if not row["sameBytes"]:raise RuntimeError("Document bytes differ from Q reference")
     page.wait_for_function("!!window.V06",timeout=45000)
     row["menuStartEnabled"]=page.locator("#startBtn").is_enabled()
     page.locator("#cfgBtn").press("Enter")
     page.fill("#distanceNumber",str(distance))
     page.fill("#session-seed","15")
     page.select_option("#shadow-mode","off")
     page.click("#cfgBack")
     page.mouse.move(285,210);page.click("#startBtn")
     page.wait_for_timeout(500)
     row["afterStart"]=snap(page)
     row["pointerLockAcquired"]=page.evaluate("document.pointerLockElement!==null")
     page.keyboard.press("r")
     try:
      page.wait_for_function("V06.snapshot.owner==='player'",timeout=35000)
      row["received"]=snap(page)
      page.mouse.down();page.wait_for_timeout(650);page.mouse.up()
      page.wait_for_function("V06.snapshot.returns>=1",timeout=20000)
      row["returned"]=snap(page)
     except Exception as error:
      row["exchangeIncomplete"]=str(error).splitlines()[0]
      row["afterExchangeWait"]=snap(page)
     page.keyboard.press("Escape");page.wait_for_timeout(250)
     row["afterEscape"]=snap(page)
     row["pauseVisible"]=page.locator("#resumeBtn").is_visible()
     if row["pauseVisible"]:
      page.click("#resumeBtn");page.wait_for_timeout(350)
      row["afterResume"]=snap(page)
     row["traceEvents"]=page.evaluate("V06.trace.filter(e=>['release','catch','edge','bounce','return','pickup','parry'].includes(e.type)).map(e=>({type:e.type,t:e.t,side:e.side})).slice(-30)")
    except Exception as error:row["failure"]=str(error).splitlines()[0]
    finally:
     save();page.close()
 browser.close()
server.shutdown();save()
print(json.dumps(out,ensure_ascii=False))
