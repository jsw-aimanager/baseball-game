"""Measure signed depth on both sides of a real animation update. No catch edits."""
from pathlib import Path
import json,sys,os
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parents[1]/'v0721/tests'))
runner=folder.parent/'verify_range.py'
exec(runner.read_text().split('def run(b,d,dx,dy,shift):')[0].replace('Path(__file__)','runner'))
assert not live
hook=' if(distance<.65&&ticks'
assert source.count(hook)==1
source=source.replace(hook,"""
 if(side==='player'){
  const depth=(p,o,n)=>p.clone().sub(o).dot(n);
  const now={s:socket.position.clone(),n:normal.clone(),t:sim},old=window.lastPocket??now;
  window.lastPocket=now;
  if(distance<.2){
   const a=depth(ball.prev,old.s,old.n),b=depth(ball.p,now.s,now.n),f=depth(ball.prev,now.s,now.n);
   (window.proximity??=[]).push({ms:sim-ball.releasedAt,phase:ball.phase,old:a,from:f,to:b,
    ball:arr(ball.p),prev:arr(ball.prev),start:arr(old.s),socket:arr(now.s),normal:arr(now.n),oldNormal:arr(old.n),
    dot:ball.v.dot(normal),delta:b-a,move:old.s.distanceTo(now.s),turn:old.n.angleTo(now.n),radius,distance,
    legal,caught:legal&&distance<radius,reflex:!!actors.player.reflex});
  }
 }
"""+hook)
code=(folder.parent/'verify_stance.py').read_text()
code=code[code.index('def trial'):code.index('with sync_playwright() as api:')]
code=code.replace(' p.close()',""" proximity=p.evaluate('window.proximity||[]')
 events=[e for e in events if e['type']!='ground']
 p.close()""")
code=code[:code.index(' print(name')]+"""
 hit=next((s for s in proximity if s['caught']),None)
 assert bool(hit)==caught,(name,hit,caught)
 print(name,caught,[(round(hit[k]*1000,2)) for k in ['old','from','to','move','turn']] if hit else round(near['gap']*1000,2),flush=True)
 return dict(name=name,speed=speed,down=down,shift=shift,walk=walk,caught=caught,hit=hit,events=events,near=near,proximity=proximity)
"""
exec(code)
cases=[[f'v{speed}-t{shift}',speed,down,shift] for speed,down,t in [(60,0,1250),(58,400,1306),(50,800,1700),(62,360,1200)] for shift in [0,*range(t-260,t+61,20)]]
cases+=[[f'v{speed}-aim{down}',speed,down,0] for speed in [58,60,62] for down in [0,160,320,480,640,800,960]]
if os.getenv('PROBE_CASES'):cases=json.loads(os.environ['PROBE_CASES'])
results=json.loads(args.output.read_text()) if args.output.exists() else []
assert [r['name'] for r in results]==[c[0] for c in cases[:len(results)]]
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 for spec in cases[len(results):]:
  results.append(trial(b,*spec))
  tmp=args.output.with_suffix('.partial')
  tmp.write_text(json.dumps(results,separators=(',',':')))
  tmp.replace(args.output)
 b.close()
