"""Reproducible visual fixture only. Use a fresh output directory.
python campus-depth/compare.py solo /tmp/campus-Q.html /tmp/campus-H29.html /tmp/solo
Requires Playwright and Chromium. Optional CHROME_PATH points to an installed executable.
"""
import hashlib
import json
import os
import sys
from pathlib import Path
from threading import Thread
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
name=sys.argv[1]
if name not in ('solo','before','final'):
    raise SystemExit("Choose solo, before or final")
q,h,out=map(Path,sys.argv[2:])
for file,digest in [(q,'17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98'),
                    (h,'cb3db6f85d41ca01c851a9aeef76fbe2a0d6eb8b5527bb10a00b4945008917ab')]:
    if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:
        raise SystemExit('Unexpected source '+str(file))
out.mkdir(exist_ok=False)

class Local(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(root),**kwargs)
    def log_message(self,*args):
        pass

sv=ThreadingHTTPServer(('127.0.0.1',0),Local)
Thread(target=sv.serve_forever,daemon=True).start()
insert="""tick(real){
 if(menuState==='play'){
   window.holdFrame=(time)=>{
    for(;sim<time;){hopComputed=false;step(.002)}
    pauseTotal=performance.now()-sim;last=sim;accumulator=0
    window.V06.tick(-100)
    return {time:sim,eye:camera.position.toArray(),fov:camera.fov,rot:camera.quaternion.toArray(),p:ball.p.toArray(),phase:ball.phase,mitt:contactFrame('player').position.toArray(),release:ball.releasedAt,owner:ball.owner,faces:renderer.info.render.triangles,draws:renderer.info.render.calls,shadow:renderer.shadowMap.enabled}
   }
   if(real!==-100)return
 }
"""

with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROME_PATH'),args=['--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':960,'height':540},device_scale_factor=1)
 p.on('pageerror',lambda e: print('ERROR',str(e)[:200]))
 p.route('https://raw.githubusercontent.com/jsw-aimanager/baseball-game/**',
         lambda r:r.fulfill(path=q if 'Catchball-' in r.request.url else h,
                            content_type='text/plain',headers={'access-control-allow-origin':'*'}))
 k=p.keyboard

 p.set_default_timeout(110000)
 if name=='solo':
  html=h.read_text(encoding='utf-8').replace('tick(real){',insert)
  p.route('**/stand.html',lambda r:r.fulfill(body=html,content_type='text/html'))
  p.goto('http://127.0.0.1:%s/stand.html'%sv.server_port)
 else:
  folder='campus-field' if name=='before' else 'campus-depth'
  spawn='p.x=9;p.z=-44;'
  main=(root/folder/'main.js').read_text(encoding='utf-8').replace('function resize(){',spawn+'renderer.render=()=>{};function resize(){')
  native=(root/folder/'runtime.js').read_text(encoding='utf-8').replace("return handed(code,pen)","return handed(code,pen).replace('tick(real){',"+json.dumps(insert)+")").replace("env.enable(true)", "window.holdFrame=(t)=>env.scope.holdFrame(t);window.ready=()=>!!env.scope.holdFrame;env.enable(true)")
  p.route('**/runtime.js',lambda r:r.fulfill(body=native,content_type='application/javascript'))
  p.route('**/main.js',lambda r:r.fulfill(body=main,content_type='application/javascript'))
  p.goto('http://127.0.0.1:%s/%s/index.html'%(sv.server_port,folder))
  p.locator('#rh').wait_for()
  p.mouse.click(480,270);p.wait_for_timeout(500);k.press('f')
 p.locator('#session-seed').evaluate('(e)=>e.value=15')
 p.locator('#startBtn').click()
 p.wait_for_function('window.ready?window.ready():!!window.holdFrame')
 for t in [440,3200,3464,3760]:
  d=p.evaluate('t=>window.holdFrame(t)',t);print(json.dumps(d))
  if d['time']!=t or d['fov']!=55:raise RuntimeError(d)
  if t==440:k.press('1')
  else:p.screenshot(path=out/(name+str(t)+'.png'))
 b.close()
