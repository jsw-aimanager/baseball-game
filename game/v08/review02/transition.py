"""Late crouch entry, late release and held turns during the same real throw.
No ball fixtures. Input changes are scheduled relative to release only."""
from pathlib import Path
folder=Path(__file__).resolve().parent
setup=(folder/'moving.py').read_text().split('exec(code)')[0]
exec(setup)
code=code.replace(" advance(120);p.keyboard.down('c')", """ advance(120)
 if mode!='entry':p.keyboard.down('c')""")
code=code.replace(" commands=[]"," commands=[(change,mode)]")
code=code.replace("  if key=='Shift':p.keyboard.press(key)","""  if key=='entry':p.keyboard.down('c')
  elif key=='rise':p.keyboard.up('c')
  elif key=='turn':p.keyboard.down('ArrowRight')
  elif key=='Shift':p.keyboard.press(key)""")
code=code.replace(" if down:"," if down:")
exec(code)
cases=[]
for mode in ['entry','rise','turn']:
 for speed,arrival,down in [(60,1250,280),(62,1202,0)]:
  for lead in [32,64,96,128,160,200,240,300,360,440,520,640]:
   cases.append((mode,speed,down,arrival-lead,lead))
import os
if os.getenv('TRANSITIONS'):
 names=set(os.environ['TRANSITIONS'].split())
 cases=[c for c in cases if f'{c[0]}-{c[1]}-{c[4]}' in names]
 assert len(cases)==len(names)
results=json.loads(args.output.read_text()) if args.output.exists() else []
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 for mode,speed,down,change,lead in cases[len(results):]:
  r=trial(b,f'{mode}-{speed}-{lead}',speed,down,0)
  r.update(mode=mode,change=change,lead=lead)
  results.append(r)
  tmp=args.output.with_suffix('.partial');tmp.write_text(json.dumps(results,separators=(',',':')));tmp.replace(args.output)
 b.close()
