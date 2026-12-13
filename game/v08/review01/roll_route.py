"""16 m player input after a throw that physically bounces and rolls."""
from pathlib import Path
import os,json
folder=Path(__file__).resolve().parent
runner=folder.parent/'verify_range.py'
import sys
sys.path.insert(0,str(folder.parents[1]/"v0721/tests"))
exec(runner.read_text().split('def run(b,d,dx,dy,shift):')[0].replace('Path(__file__)','runner'))
assert not live
source=source.replace('if(row.ms%20===0||distance<.55)','if(row.ms%20===0||distance<.28)').replace('const row={ms:sim-ball.releasedAt,','const row={phase:ball.phase,pick:pick?.hand,ms:sim-ball.releasedAt,')
def run(b,key,at,down,c,seed=15):
 p,errors=local_page(b,source)
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed',str(seed))
 p.evaluate("""()=>{for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value=1500;
    document.querySelector('#pitch-partner-speed').value=40}""")
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.mouse.move(285,210);p.click('#startBtn');p.wait_for_function('V06.snapshot.locked')
 def step(ms):p.evaluate('ms=>advanceTo(ms)',ms)
 step(120)
 if c:p.keyboard.down('c')
 if down:
  p.keyboard.down('ArrowDown');step(120+down);p.keyboard.up('ArrowDown')
 step(at)
 if key!='none':p.keyboard.press(key)
 step(at+2580)
 if c:p.keyboard.up('c')
 events=p.evaluate("V06.trace.filter(e=>e.type.startsWith('pickup')||['release','ground','wall','pocket-contact','catch','edge'].includes(e.type))")
 samples=p.evaluate('samples')
 assert not errors and samples,(errors,events)
 near=min((s for s in samples if s['ms']>=at),key=lambda r:r['gap'])
 result=dict(seed=seed,key=key,at=at,down=down,c=c,owner=p.evaluate('V06.snapshot.owner'),near=near,events=events,samples=samples)
 print([seed,key,at,down,c],result['owner'],near['phase'],near['ms'],round(near['gap'],4),near['socket'] if 'socket' in near else near['pocket'],[(e['type'],e['t']-events[0]['t']) for e in events if e['type']!='ground'],flush=True)
 p.close()
 return result
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for spec in json.loads(os.getenv('ROLL','[["e",3200,1020,1],["q",3200,1020,1],["e",3400,1020,0],["q",3400,1020,0],["none",3200,1020,1],["e",2400,1020,1]]')):
  results.append(run(b,*spec));args.output.write_text(json.dumps(results,separators=(',',':')))
 b.close()
