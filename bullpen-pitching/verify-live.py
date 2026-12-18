from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os,json
f=Path(__file__).parent/'Bullpen-0.1.1-3D.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv("CHROME") or None,args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':640,'height':360},offline=True)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)[:120]))
 p.add_init_script("""window.sounds=[];window.AudioContext=class extends AudioContext{
 createBufferSource(){const s=super.createBufferSource(),start=s.start.bind(s);s.start=(...a)=>{sounds.push([V06.snapshot.sim,s.buffer.length]);return start(...a)};return s}
 }""")
 p.goto(f.resolve().as_uri())
 p.wait_for_function('!!window.V06')
 ev=p.evaluate
 print('webgl2',ev("!!document.querySelector('#legacy3d').getContext('webgl2')"),b.version)
 ev("""()=>{for(const [k,v] of Object.entries({'session-seed':15,'pitch-partner-speed':100,'pitch-partner-rpm':2000,'control-partner-upCm':0,'control-partner-gain':2,'control-partner-radiusCm':0})){document.getElementById(k).value=v}}""")
 p.click('#startBtn')
 def wait(t):p.wait_for_function('t=>V06.snapshot.sim>=t',arg=t,timeout=120000)
 def show(label):
  print(label,ev("()=>{let s=V06.snapshot;return [s.sim,s.id,s.owner,s.view,s.stance.pocket,s.locked,V06.trace.filter(e=>['catch','edge','new-ball','release','presentation','parry'].includes(e.type)).map(e=>[e.t,e.type,e.side,e.accepted]),sounds]}"))
 def move(x,y,buttons=0):
  ev("([movementX,movementY,buttons])=>document.querySelector('canvas').dispatchEvent(new PointerEvent('pointermove',{pointerType:'mouse',movementX,movementY,buttons}))",[x,y,buttons])
 wait(400);show('ready')
 move(30,0,2);wait(690);show('look');move(-30,0,2)
 p.keyboard.press('h');p.keyboard.press('h');p.keyboard.press('h')
 p.wait_for_function("V06.trace.some(e=>e.type==='presentation'&&V06.snapshot.sim-e.t>=320)",timeout=120000)
 show('present')
 if 'miss' not in sys.argv:move(0,-438)
 p.wait_for_function("V06.trace.some(e=>e.type==='release'&&V06.snapshot.sim-e.t>=900)",timeout=120000)
 show('result')
 if ev("V06.snapshot.owner==='player'"):
  p.mouse.down();p.wait_for_timeout(750);p.mouse.up()
 wait(6800);show('next')
 if ev("V06.snapshot.owner==='player'"):
  wait(9600);show('late')
  print(ev("V06.trace.filter(x=>x.type.includes('transfer')||x.type.includes('fail')).map(e=>[e.t,e.type,e.gap])"))
 p.keyboard.press('Escape');p.wait_for_selector('#resumeBtn')
 p.click('#resumeBtn');p.wait_for_function('V06.snapshot.locked')
 print('resume ok, errors',errors);assert not errors
 b.close()
