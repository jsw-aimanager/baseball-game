"""Serve both builds under the same isolated origin. No personal profile."""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[2]/'v0721/tests'))
from browser_setup import browser_launch
url='http://127.0.0.1:8149/one.html'
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());p=b.new_page()
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 html=Path(sys.argv[1]).read_text(encoding='utf8')
 p.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=html) if r.request.url==url else r.abort())
 def open_game():
  p.goto(url);p.wait_for_function('!!window.V06');p.locator('#cfgBtn').press('Enter')
 def change(id,value):
  p.evaluate("id=>{for(let a=document.getElementById(id);a;a=a.parentElement) if(a.tagName==='DETAILS')a.open=true}",id)
  f=p.locator('#'+id);f.fill(str(value));f.press('Tab')
 def get():
  return p.evaluate("""()=>Object.fromEntries([...document.querySelectorAll('input')].filter(f=>/^control-|^pitch-/.test(f.id)).map(f=>[f.id,f.type==='checkbox'?f.checked:f.value]))""")
 open_game();change('pitch-partner-speed',87)
 prev=p.evaluate("JSON.parse(localStorage.getItem('catch08.control.1'))")
 angles={f'control-{s}-{k}':str(v) for s in ['player','partner'] for k,v in [('phase',180),('axis',16),('gyro',13)]}
 assert all(prev[k]==v for k,v in angles.items()) and prev['pitch-partner-speed']=='87'
 html=(d.parents[1]/'catchball-0.8.1.html').read_text(encoding='utf8')
 open_game();now=get()
 assert all(now[k]=='0' for k in angles) and now['pitch-partner-speed']=='87'
 assert '구분할 수 없어' in p.locator('body').text_content()
 for k,v in angles.items():change(k,v)
 change('control-partner-axis',23);change('control-player-gain',1.4)
 open_game();again=get()
 for k,v in {**angles,'control-partner-axis':'23','control-player-gain':'1.4','pitch-partner-speed':'87'}.items():assert again[k]==v,(k,again[k],v)
 assert prev==p.evaluate("JSON.parse(localStorage.getItem('catch08.control.1'))")
 prev.update({'control-player-axis':'21','control-partner-gyro':'9','control-partner-gain':'1.3'})
 p.evaluate("v=>{localStorage.removeItem('catch08.control.2');localStorage.setItem('catch08.control.1',JSON.stringify(v))}",prev)
 open_game();last=get()
 assert last['control-player-axis']=='21' and last['control-partner-gyro']=='9' and last['control-partner-gain']=='1.3' and last['control-player-phase']=='0'
 assert not errors,errors
 print('PASS v1 speed only, six legacy defaults reset, v1 retained, explicit v2 angles survive reload, custom old values retained.')
 b.close()
