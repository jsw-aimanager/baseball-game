"""Actual keyboard events, deterministic intervals in the game's fixed-step coordinator."""
from pathlib import Path
import os
base=Path(__file__).with_name('verify_range.py').read_text()
exec(base.split('def run(b,d,dx,dy,shift):')[0])
assert not live
source=source.replace('const row={ms:sim-ball.releasedAt,','''const row={phase:ball.phase,low:actors.player.low,
   armLength:(body.leftWrist.position.length()+body.leftWrist.parent.position.length())*player.root.scale.x,
   eye:arr(eye6()),ms:sim-ball.releasedAt,''').replace('if(row.ms%20===0||distance<.55)','if(row.ms%20===0||distance<.55||Math.abs(row.p[2])<.5)')
def trial(b,name,speed,down,shift,walk=0):
 p,errors=local_page(b,source)
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed','15')
 p.evaluate("""v=>{for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500';
 document.querySelector('#pitch-partner-speed').value=v}""",speed)
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.mouse.move(285,210);p.click('#startBtn')
 p.wait_for_function('V06.snapshot.locked')
 def advance(ms):p.evaluate('ms=>advanceTo(ms)',ms)
 advance(120);p.keyboard.down('c')
 commands=[]
 if down:
  p.keyboard.down('ArrowDown');commands.append((120+down,'ArrowDown'))
 if walk:
  p.keyboard.down('d');commands.append((120+walk,'d'))
 if shift:commands.append((shift,'Shift'))
 for t,key in sorted(commands):
  advance(t)
  if key=='Shift':p.keyboard.press(key)
  else:p.keyboard.up(key)
 advance(3600 if speed<60 else 1650)
 p.keyboard.up('c')
 rows=p.evaluate('samples')
 events=p.evaluate("V06.trace.filter(e=>['release','parry','ground','wall','pocket-contact','catch','edge','parry-blocked'].includes(e.type))")
 assert not errors and rows,(errors,events)
 near=min(rows,key=lambda x:x['gap'])
 caught=p.evaluate("V06.snapshot.owner==='player'")
 p.close()
 print(name,caught,near['phase'],near['ms'],round(near['gap'],4),*[list(map(lambda a:round(a,3),near[k])) for k in ['p','pocket','target','view']],round(near['required'],3),round(near['armLength'],3),[(e.get('accepted'),e.get('reason')) for e in events if e['type']=='parry'],flush=True)
 return dict(name=name,speed=speed,down=down,shift=shift,walk=walk,caught=caught,near=near,events=events,samples=rows)
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 results=[]
 for spec in json.loads(os.getenv('CASES','[["neutral",60,0,0],["aim",60,280,0],["early",60,0,400],["shift",60,0,1090],["far",60,280,1090,660],["bounce",54,780,0],["roller",40,1020,0]]')):
  results.append(trial(b,*spec))
  args.output.write_text(json.dumps(results,separators=(',',':')))
 b.close()
