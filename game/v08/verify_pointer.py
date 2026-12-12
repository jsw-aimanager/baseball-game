"""Observe real pointer events in the unmodified offline build, without writing game state."""
from pathlib import Path
exec(Path(__file__).with_name('verify_contact.py').read_text().split('with sync_playwright() as api:')[0])
import os
watch="""()=>{
 window.events=[];
 const view=()=>{let {yaw,pitch}=V06.snapshot.view;return [yaw,pitch]};
 window.mark=type=>events.push({type,t:performance.now(),view:view(),locked:V06.snapshot.locked});
 for(let type of ['pointerdown','pointerup','pointermove','pointerlockchange','pointerlockerror','keydown','keyup','click','blur']){
  window.addEventListener(type,e=>{
   const r={type,t:performance.now(),ts:e.timeStamp,target:e.target.id||e.target.tagName,key:e.code,
    client:[e.clientX,e.clientY],screen:[e.screenX,e.screenY],delta:[e.movementX,e.movementY],
    trusted:e.isTrusted,locked:V06.snapshot.locked,view:view()};
   events.push(r);queueMicrotask(()=>r.end=view());
  },true)
 }
}"""
def setup(b,d):
 p=b.new_page(viewport={'width':570,'height':420},offline=True)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(args.candidate.resolve().as_uri());p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',str(d));p.fill('#session-seed','15')
 p.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.evaluate(watch);p.mouse.move(285,210);p.click('#startBtn')
 p.wait_for_function('V06.snapshot.locked')
 return p,errors
def probe(b):
 p,errors=setup(b,8)
 mark=lambda name:p.evaluate('name=>mark(name)',name)
 def save():
  args.output.write_text(json.dumps(dict(events=p.evaluate('events'),errors=errors),indent=1))
 for i in range(6):
  p.wait_for_timeout(350);mark('stationary'+str(i));save()
  if i%2==0:
   p.evaluate('document.exitPointerLock()');p.wait_for_function('!V06.snapshot.locked')
   p.wait_for_timeout(250);mark('unlocked')
   p.mouse.move(285,210);p.mouse.move(295,204)
  else:
   mark('locked-move');p.mouse.move(245,198);p.mouse.move(255,192)
  mark('moved');p.keyboard.press('Escape');p.click('#resumeBtn')
  p.wait_for_function('V06.snapshot.locked')
 p.wait_for_timeout(300);mark('done');save()
 assert not errors
 p.close()
if __name__=='__main__':
 with sync_playwright() as api:
  b=api.chromium.launch(**browser_launch());probe(b);b.close()
