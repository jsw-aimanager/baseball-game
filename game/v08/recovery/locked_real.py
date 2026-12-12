"""Unmodified offline build. Use wall-time input scheduling independent of browser response delay."""
import asyncio,base64,sys,time
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
from verify_pointer import *
from playwright.async_api import async_playwright
capture=(folder/'live4.py').read_text().split('capture="""')[1].split('"""')[0]
async def interval(start,end,duration):
 task=asyncio.create_task(start())
 await asyncio.sleep(duration/1000)
 await asyncio.gather(task,end())
async def trial(b,case,index):
 key,seed,angle,power=case
 name=args.output.stem+'-'+str(index)+'-'+key
 p=await b.new_page(viewport={'width':570,'height':420},offline=True)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 await p.goto(args.candidate.resolve().as_uri());await p.wait_for_function('!!window.V06')
 await p.locator('#cfgBtn').press('Enter');await p.fill('#distanceNumber','16');await p.fill('#session-seed',str(seed))
 if key!='return':
  for t in ['나와 파트너의 투구 변수','파트너의 투구']:await p.get_by_text(t,exact=True).click()
  await p.fill('#pitch-partner-speed','40')
 await p.select_option('#shadow-mode','off');await p.click('#cfgBack')
 await p.evaluate(watch);await p.evaluate(capture)
 await p.wait_for_function('!document.querySelector("#startBtn").disabled')
 await p.mouse.move(285,210);await p.click('#startBtn')
 r=dict(case=case,name=name,errors=errors)
 async def wait(s):await p.wait_for_function(s,timeout=55000)
 async def snap():return await p.evaluate('V06.snapshot')
 async def shot(tag):await p.screenshot(path=str(args.output.with_name(name+'-'+tag+'.png')))
 try:
  await wait('V06.snapshot.locked')
  await wait('V06.trace.some(e=>e.type==="release")')
  start=await p.evaluate('V06.trace.find(e=>e.type==="release").t')
  if key=='return':await wait("V06.snapshot.owner==='player'")
  arrow='ArrowDown' if angle>0 else 'ArrowUp'
  await interval(lambda:p.keyboard.down(arrow),lambda:p.keyboard.up(arrow),abs(angle))
  await wait('V06.snapshot.sim>='+str(start+(1400 if key=='return' else power)))
  await p.wait_for_timeout(350)
  r['before']=await snap();r['aim']=r['before']['view']
  if key=='return':
   await interval(p.mouse.down,p.mouse.up,power)
   await wait('V06.trace.some(e=>e.type==="release"&&e.side==="player")')
   sent=await p.evaluate('V06.trace.find(e=>e.type==="release"&&e.side==="player").t')
   await wait('V06.snapshot.sim>='+str(sent+420));await shot('reach')
   await wait("V06.snapshot.returns>0||V06.snapshot.sim>"+str(sent+14500))
  else:
   if key.startswith('cancel'):
    await interval(lambda:p.keyboard.press(key[-1]),lambda:p.keyboard.press('a'),65)
   else:await p.keyboard.press(key)
   await wait('V06.snapshot.sim>='+str(r['before']['sim']+3000))
  r['after']=await snap();await shot('hold')
  if key=='return' and r['after']['returns']:
   await wait("V06.trace.filter(e=>e.type==='release'&&e.side==='partner').length>=2")
  elif r['after']['owner']=='player':
   await interval(p.mouse.down,p.mouse.up,850)
   await wait('V06.trace.some(e=>e.type==="release"&&e.side==="player")')
 except Exception as exc:r['failure']=str(exc)[:200]
 data=await p.evaluate('()=>{movieRec.stop();return movieDone}')
 args.output.with_name(name+'.webm').write_bytes(base64.b64decode(data))
 r.update(await p.evaluate("""()=>({timeline,events,trace:V06.trace.filter(e=>e.type!=='near-hand')})"""))
 print(time.strftime('%T'),name,r.get('aim'),r.get('after',{}).get('view'),r.get('failure'),errors[:1],[(e['type'],e['t']) for e in r['trace'] if e['type'].startswith('pickup') or e['type'] in ['ground','edge','catch','release']][:15],flush=True)
 await p.close();return r
async def main():
 async with async_playwright() as api:
  b=await api.chromium.launch(**browser_launch());results=[]
  for case in json.loads(os.environ['CASES']):
   results.append(await trial(b,case,len(results)));args.output.write_text(json.dumps(results,separators=(',',':')))
  await b.close()
asyncio.run(main())
