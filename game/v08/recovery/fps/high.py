"""Conditional jump envelope only, never loaded by the game."""
from pathlib import Path
folder=Path(__file__).parent.resolve()
__file__=str(folder.parent/'probe.py')
exec(Path(__file__).read_text().rsplit('with sync_playwright() as api:',1)[0])
jump="Math.max(0,2.73*(sim-ball.releasedAt-218)/1000-4.903325*((sim-ball.releasedAt-218)/1000)**2)"
anchor="const jump=side==='player'?"
assert source.count(anchor)==2
source=source.replace(anchor,'const jump=side==="partner"&&ball.lastThrower==="player"&&!ball.owner?'+jump+':side==="player"?').replace('goal.y,.085,2.03','goal.y,.085,2.03+'+jump)
old=json.loads((folder/'field.json').read_text())
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 p,err=local_page(b,instrument(source));out={}
 for k,v in old.items():
  if v['owner']:continue
  r=p.evaluate('field',cases[k]);assert not err,err
  out[k]=r;n=r['near']
  print(k,r['owner'],round(n['p'][1],3),round(n['socket'][1],3),round(n['gap']*1000,2),flush=True)
  args.output.write_text(json.dumps(out))
 b.close()
