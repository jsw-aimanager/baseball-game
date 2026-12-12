"""Unmodified offline HTML, real-time input. Time conditions read game clock only."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from verify_pointer import *
def trial(b,key,c,at):
 p=b.new_page(viewport={'width':570,'height':420},offline=True)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(args.candidate.resolve().as_uri());p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed','15')
 for title in ['나와 파트너의 투구 변수','나의 송구','파트너의 투구']:p.get_by_text(title,exact=True).click()
 for side in ['player','partner']:p.fill('#pitch-'+side+'-rpm','1500')
 p.fill('#pitch-partner-speed','40')
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.evaluate(watch);p.mouse.move(285,210);p.click('#startBtn')
 rec=dict(key=key,c=c,at=at,errors=errors)
 try:
  p.wait_for_function('V06.snapshot.locked')
  p.wait_for_function('V06.trace.some(e=>e.type==="release")',timeout=60000)
  start=p.evaluate('V06.trace.find(e=>e.type==="release").t')
  def advance(ms):p.wait_for_function('t=>V06.snapshot.sim>=t',arg=start+ms,timeout=60000)
  advance(120)
  if c:p.keyboard.down('c')
  p.keyboard.down('ArrowDown');advance(1140);p.keyboard.up('ArrowDown')
  advance(at);rec['before']=p.evaluate('V06.snapshot')
  p.keyboard.press(key)
  advance(at+2600);rec['after']=p.evaluate('V06.snapshot')
  if c:p.keyboard.up('c')
  if rec['after']['owner']=='player':
   p.keyboard.press('r');p.wait_for_function('gripDialog.open',timeout=12000);p.keyboard.press('Escape')
   rec['afterR']=p.evaluate('V06.snapshot')
 except Exception as exc:rec['failure']=str(exc)[:220]
 rec.update(events=p.evaluate('events'),trace=p.evaluate("""V06.trace.filter(e=>e.type!=='near-hand'||e.side==='player'&&e.t%40===0)"""))
 print(key,c,at,rec.get('failure'),rec.get('after',{}).get('owner'),[(e['type'],e['t']) for e in rec['trace'] if e['type'].startswith('pickup') or e['type'] in ['release','catch','edge']],flush=True)
 p.close();return rec
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for spec in [('e',1,3200),('q',1,3200),('e',0,3400),('q',0,3400)]:
  results.append(trial(b,*spec));args.output.write_text(json.dumps(results,separators=(',',':')))
 b.close()
