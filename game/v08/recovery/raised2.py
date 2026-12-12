"""Run existing input regression with passive VP8 recorder and unchanged default RPM."""
from pathlib import Path
import sys,base64
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
from verify_pointer import *
capture=(folder/'live4.py').read_text().split('capture="""')[1].split('"""')[0]
def record_setup(b,d):
 p=b.new_page(viewport={'width':570,'height':420},offline=True)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(args.candidate.resolve().as_uri());p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',str(d));p.fill('#session-seed','15')
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.evaluate(watch);p.evaluate(capture)
 p.mouse.move(285,210);p.click('#startBtn');p.wait_for_function('V06.snapshot.locked')
 return p,errors
code=(folder.parent/'verify_pointer_play.py').read_text()
code=code.replace('p,errors=setup(b,d)','p,errors=record_setup(b,d)')
code=code.replace(" p.close();return row",""" data=p.evaluate('()=>{movieRec.stop();return movieDone}')
 args.output.with_name(args.output.stem+'-'+str(d)+'.webm').write_bytes(base64.b64decode(data))
 row['timeline']=p.evaluate('timeline')
 p.close();return row""")
code=code.replace("  check('locked')","""  check('locked');p.wait_for_function('events.some(e=>e.type==="pointermove"&&e.delta[0]===-232)',timeout=4500)
  unlock()
  btn=next(e for e in p.evaluate('events') if e.get('target')=='startBtn' and e['type']=='pointerdown')
  x,y=map(int,btn['client']);p.mouse.move(x,y-100);check('raise')""")
exec(code)
