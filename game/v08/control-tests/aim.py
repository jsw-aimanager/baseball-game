"""Same seed, actual C before/after lock, standing. Keep compact records."""
from pathlib import Path
__file__=str(Path(__file__).resolve().parents[1]/'review01/crouch_target.py')
exec(Path(__file__).read_text().split('\nwith sync_playwright() as api:')[0])
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 rows=[]
 for d in [16,8,28]:
  group=[]
  for mode in ['standing','pre','post']:
   r=trial(b,d,mode)
   r.pop('samples')
   rows.append(r);group.append(r)
   args.output.write_text(json.dumps(rows,indent=1))
  assert group[1]['aims'][0]['low']>.95
  assert all(g['aims'][0]['target']==group[0]['aims'][0]['target'] for g in group)
  assert all(g['release'][k]==group[0]['release'][k] for g in group for k in ['p','v','w','q'])
