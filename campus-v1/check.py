from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import sys,os
class Server(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Server)
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as w:
 b=w.chromium.launch(proxy={'server':os.environ['HTTPS_PROXY']} if len(sys.argv)>1 and os.getenv('HTTPS_PROXY') else None,executable_path=os.environ.get('CHROME'),args=['--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':640,'height':412})
 page.on('response',lambda r: print(r.status,r.headers.get('content-type'),r.url.split('/')[-1]))
 page.on('pageerror',lambda e: print('ERROR',e))
 page.on('console',lambda e: print(e.text[:120]) if e.type in ('error','log') else None)
 page.on('requestfailed',lambda r:print(r.url,r.failure))
 page.set_default_navigation_timeout(90000)
 page.goto(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:%s/campus-v1/index.html'%server.server_port,wait_until='domcontentloaded')
 if page.title().startswith('External Content Notice'):
  print('Notice',page.url)
  page.get_by_text('Open the page',exact=True).click(timeout=60000)
  print(page.url)
 page.wait_for_selector('canvas',timeout=100000)
 page.wait_for_timeout(450)
 def show():
  print(page.locator('body').inner_text(),page.evaluate('!!document.pointerLockElement'),flush=True)
 show()
 page.screenshot(path='/tmp/campus.jpg')
 page.mouse.click(320,206);page.wait_for_timeout(350)
 k=page.keyboard
 k.press('f')
 page.wait_for_timeout(400);show()
 page.mouse.down();page.mouse.up()
 page.wait_for_function("document.querySelector('#hint').textContent.includes('돌아오는 공 ·')||document.querySelector('#hint').textContent.includes('회수')",timeout=22000);show()
 page.wait_for_function("+document.querySelector('canvas').dataset.returnTime>.32")
 k.press('Shift')
 page.wait_for_function("document.querySelector('#score').textContent.includes('포구 1')",timeout=22000);show()
 page.evaluate('document.exitPointerLock()')
 page.wait_for_timeout(300);show()
 page.mouse.click(430,280);page.wait_for_timeout(400);show()

 def move(key,index,target,sign,fast=False):
  if fast:k.down('Space')
  page.evaluate("""([i,t,s,key])=>{
   function poll(){
    if(+document.querySelector('canvas').dataset.pose.split(',')[i]*s>=t*s)
     window.dispatchEvent(new KeyboardEvent('keyup',{code:'Key'+key.toUpperCase()}))
    else requestAnimationFrame(poll)
   }
   poll()
  }""",[index,target,sign,key])
  k.down(key)
  page.wait_for_function("([i,t,s])=>Number(document.querySelector('canvas').dataset.pose.split(',')[i])*s>=t*s",arg=[index,target,sign],timeout=90000)
  k.up(key)
  if fast:k.up('Space')
  print(page.locator('canvas').get_attribute('data-pose'))
 k.press(']')
 k.press('c')
 move('w',2,-9.2,-1,True)
 move('w',2,-10.74,-1)
 k.press('f');page.wait_for_timeout(450);show()
 page.mouse.down();page.mouse.up()
 page.wait_for_function("document.querySelector('#hint').textContent.includes('돌아오는 공 ·')",timeout=22000)
 page.wait_for_function("+document.querySelector('canvas').dataset.returnTime>.32")
 k.press('Shift')
 page.wait_for_function("document.querySelector('#score').textContent.includes('포구 2')",timeout=22000);show()
 k.press('c')
 move('d',0,8.74,1)
 move('w',2,-43.45,-1,True)
 k.press('f');page.wait_for_timeout(400);show()
 page.screenshot(path='/tmp/inside.jpg')

 assert '실내 불펜' in page.locator('#zone').inner_text()
 assert '감도 9' in page.locator('#score').inner_text()
 k.press('c');k.press('f');page.wait_for_timeout(650);show()
 assert '자유 이동' in page.locator('#zone').inner_text()
 assert page.locator('canvas').get_attribute('data-pose').split(',')[1]=='1.650'

