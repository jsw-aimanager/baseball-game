"""Read-only file:// Chromium playback. No game clock writes, fixtures or patched page source."""
from pathlib import Path
import sys,base64,time
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
from verify_pointer import *
capture="""()=>{
 const stream=document.querySelector('#legacy3d').captureStream(30);
 const rec=window.movieRec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8'});
 const chunks=[];rec.ondataavailable=e=>chunks.push(e.data);
 window.movieDone=new Promise(resolve=>rec.onstop=()=>{const reader=new FileReader();
 reader.onload=()=>resolve(reader.result.split(',')[1]);reader.readAsDataURL(new Blob(chunks))});
 window.timeline=[];rec.start();
 function inspect(){const s=V06.snapshot;
  const h=V06.humanBodies.partner;
  const point=n=>{const e=n.matrixWorld.elements;return e.slice(12,15)};
  const bone=n=>point(h.body.skeleton.getBoneByName(n));
  timeline.push([performance.now(),s.sim,s.owner,s.phase,s.attachment,s.p,s.stance.pocket,point(V06.humanBodies.player.visibleGrip),
     point(h.visiblePocket),point(h.visibleGrip),bone('Hips'),bone('LeftFoot'),bone('RightFoot'),bone('Head'),s.view.pitch,point(h.root),h.root.parent.rotation.y]);
  if(rec.state==='recording')requestAnimationFrame(inspect)
 }
 inspect()
}"""
def trial(b,case):
 key,seed,side,at,dy,hold,dx=case
 name=args.output.stem+'-'+str(len(results))+'-'+key
 p=b.new_page(viewport={'width':570,'height':420},offline=True)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(args.candidate.resolve().as_uri());p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed',str(seed))
 if key in ['e','q','none','cancel']:
  for t in ['나와 파트너의 투구 변수','파트너의 투구']:p.get_by_text(t,exact=True).click()
  p.fill('#pitch-partner-speed','40')
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.evaluate(watch);p.evaluate(capture)
 p.mouse.move(285,210);p.click('#startBtn')
 if p.evaluate('!V06.trace.some(e=>e.type==="start")'):p.click('#startBtn')
 r=dict(case=case,name=name,errors=errors)
 def wait(s,t=75000):p.wait_for_function(s,timeout=t)
 def advance(at):wait('V06.snapshot.sim>='+str(at))
 def snap():return p.evaluate('V06.snapshot')
 def shot(tag):p.screenshot(path=str(args.output.with_name(name+'-'+tag+'.png')))
 try:
  wait('V06.snapshot.locked')
  wait('V06.trace.some(e=>e.type==="release")')
  start=p.evaluate('V06.trace.find(e=>e.type==="release").t')
  if key!='return':
   advance(start+120);p.keyboard.down('ArrowDown');wait("V06.snapshot.view.pitch>=.82");p.keyboard.up('ArrowDown')
   if side:p.keyboard.press('v')
   advance(start+at);r['before']=snap()
   if key!='none':p.keyboard.press(key if key!='cancel' else 'e')
   if key=='cancel':p.keyboard.press('a')
   advance(start+at+360);shot('reach')
   advance(start+at+2650);r['after']=snap();shot('hold')
   if r['after']['owner']=='player':
    if side:p.keyboard.press('v')
    p.keyboard.press('r');wait('gripDialog.open',15000)
    p.keyboard.press('Escape');r['grip']=snap()
    p.mouse.down();p.wait_for_timeout(850);p.mouse.up()
    wait('V06.trace.some(e=>e.type==="release"&&e.side==="player")',25000)
    r['sent']=snap()
  else:
   advance(start+1000)
   if snap()['owner']!='player':raise ValueError('first catch failed')
   p.evaluate('document.exitPointerLock()');wait('!V06.snapshot.locked')
   x,y=p.evaluate('events.find(e=>e.type==="pointerdown"&&e.target==="startBtn").client')
   p.mouse.move(int(x)+dx,int(y)+dy)
   r['aim']=snap()['view']
   if side:p.keyboard.press('v')
   p.wait_for_timeout(350);p.mouse.down();p.wait_for_timeout(hold);p.mouse.up()
   wait('V06.trace.some(e=>e.type==="release"&&e.side==="player")',30000)
   sent=p.evaluate('V06.trace.find(e=>e.type==="release"&&e.side==="player").t')
   advance(sent+510);shot('reach')
   wait("V06.snapshot.returns>0||V06.snapshot.sim>"+str(sent+16000))
   r['after']=snap();shot('hold')
   if r['after']['returns']:
    wait("V06.trace.filter(e=>e.type==='release'&&e.side==='partner').length>=2",35000)
    r['sent']=snap()
 except Exception as exc:r['failure']=str(exc)[:160]
 data=p.evaluate('()=>{movieRec.stop();return movieDone}')
 args.output.with_name(name+'.webm').write_bytes(base64.b64decode(data))
 r.update(p.evaluate("""()=>({timeline,events,trace:V06.trace.filter(e=>e.type!=='near-hand')})"""))
 print(time.strftime('%T'),name,case,r.get('failure'),errors[:1],r.get('after',{}).get('owner'),[(e['type'],e['t']) for e in r['trace'] if e['type'].startswith('pickup') or e['type'] in ['ground','edge','catch','release']][:15],flush=True)
 p.close();return r
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for case in json.loads(os.environ['CASES']):
  results.append(trial(b,case));args.output.write_text(json.dumps(results,separators=(',',':')))
 b.close()
