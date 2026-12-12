from verify_pointer import *
import math
def trial(b,d):
 p,errors=setup(b,d)
 row={'distance':d,'checks':[]}
 wait=lambda expr:p.wait_for_function(expr,timeout=35000)
 def check(name):
  p.evaluate('name=>mark(name)',name)
  v=p.evaluate('V06.snapshot')
  row['checks'].append([name,v['view']['yaw'],v['view']['pitch'],v['locked'],v['owner'],v['attachment']])
  return v
 def unlock():
  p.evaluate('document.exitPointerLock()');wait('!V06.snapshot.locked')
  p.wait_for_timeout(150)
 def button(id):
  box=p.locator('#'+id).bounding_box()
  p.click('#'+id);wait('V06.snapshot.locked')
  p.wait_for_timeout(300);check(id)
  return [int(box[k]+box[w]/2) for k,w in [('x','width'),('y','height')]]
 try:
  check('locked')
  wait("V06.snapshot.owner==='player'")
  v=check('caught')
  if d==8:
   p.keyboard.press('r');wait('gripDialog.open&&!V06.snapshot.locked')
   orig=check('open')
   p.click('#twoGrip')
   x,y=button('gripCancel')
   assert p.evaluate('V06.snapshot.q')==orig['q']
   unlock();p.mouse.move(x+10,y+50);check('cancelMouse')
   p.keyboard.press('Escape');button('resumeBtn')
   p.keyboard.press('r');wait('gripDialog.open&&!V06.snapshot.locked')
   p.click('#fourGrip');box=p.locator('#gripView').bounding_box()
   x,y=[box[k]+box[w]/2 for k,w in [('x','width'),('y','height')]]
   p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+39,y,steps=4);p.mouse.move(x+39,y-30,steps=4);p.mouse.up()
   x,y=button('gripApply');unlock();p.mouse.move(x-10,y-41)
  else:
   unlock()
   # Fixed manual mouse offsets for the two return attempts.
   btn=next(e for e in p.evaluate('events') if e.get('target')=='startBtn' and e['type']=='pointerdown')
   x,y=map(int,btn['client']);p.mouse.move(x+3,y-{16:33,28:78}[d])
  check('aim');assert p.evaluate("events.filter(e=>e.type==='pointermove').at(-1).target!=='editGrip'")
  p.wait_for_timeout(350);p.mouse.down();p.wait_for_timeout(850);p.mouse.up()
  wait("V06.trace.some(e=>e.type==='release'&&e.side==='player')")
  wait("V06.snapshot.returns>0||V06.trace.some(e=>e.type==='release'&&e.side==='player'&&V06.snapshot.sim-e.t>1900)")
  check('end')
 except Exception as exc:row['failure']=str(exc)[:300]
 row.update(events=p.evaluate('events'),errors=errors,returns=p.evaluate('V06.snapshot.returns'),
   trace=p.evaluate("""V06.trace.filter(e=>['parry','release','catch','edge','pocket-contact','transfer','near-hand','wall','ground','lock-error'].includes(e.type)||e.type.startsWith('grip'))"""))
 p.close();return row
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 rows=[]
 for d in map(int,os.getenv('DISTANCES','8 16 28').split()):
  r=trial(b,d);rows.append(r)
  print(d,r.get('failure'),r['checks'],r['returns'],flush=True)
  args.output.write_text(json.dumps(rows,indent=1))
 b.close()
