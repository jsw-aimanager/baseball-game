"""Symmetric static isolated tests for both teams. Includes real legacy socket separation."""
from pathlib import Path
folder=Path(__file__).resolve().parent
base=(folder.parent/'review01'/'backside.py').read_text().rsplit('with sync_playwright() as api:',1)[0]
exec(base)
initial=TEST
raw=source
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for side in ['player','partner']:
  TEST=initial
  source=raw
  if side=='partner':
   TEST=TEST.replace("contactFrame('player')","contactFrame('partner')").replace("ball.lastThrower='partner'","ball.lastThrower='player'").replace('player.pocket','partner.pocket').replace('player.glove','partner.glove').replace('humanBodies.player','humanBodies.partner').replace("owner==='player'","owner==='partner'")
   source=source.replace("if(side==='player'&&!window.travel)","if(side==='partner'&&!window.travel)")
  for kind in ['visible-only','hidden-only','backside','front-away','rear-deeper']:
   p,errors=local_page(b,instrument(source))
   row=p.evaluate('k=>contactFixture(k)',kind)
   assert not errors and row['travel'],errors
   row['expected']=side if kind=='visible-only' else None
   row['side']=side
   row['pass']=row['owner']==row['expected']
   print(side,kind,row['owner'],row['pass'],*[round(row['travel'][k],5) for k in ['from','to','dot','distance']],flush=True)
   results.append(row);p.close()
   args.output.write_text(json.dumps(results,indent=1))
 b.close()
sys.exit(int(not all(r['pass'] for r in results)))
