"""Deliberately falsify the contact gate. Exit 1 on a physically wrong catch."""
from pathlib import Path
runner=Path(__file__).resolve().parents[1]/'verify_contact.py'
exec(runner.read_text().split('with sync_playwright() as api:')[0].replace('Path(__file__)','runner'))
def sub(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
TEST=sub(TEST,"incoming?.021:-.021","kind==='rear-deeper'||kind==='backside'?-.021:.021")
TEST=sub(TEST,"kind!=='backside'","kind!=='backside'&&kind!=='front-away'")
TEST=sub(TEST,'return {kind,owner,','return {kind,owner,travel:window.travel,')
source=sub(source,' if(distance<.65&&ticks',""" if(side==='player'&&!window.travel){
 const depth=v=>v.clone().sub(socket.position).dot(normal);
 window.travel={from:depth(ball.prev),to:depth(ball.p),dot:ball.v.dot(normal),distance,radius,legal,closest:depth(closest),p:arr(ball.p),prev:arr(ball.prev),normal:arr(normal)};
 }
 if(distance<.65&&ticks""")
TEST=sub(TEST,'const before=arr(wp(player.pocket))','window.travel=null;const before=arr(wp(player.pocket))')
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for kind in ['visible-only','hidden-only','backside','front-away','rear-deeper']:
  p,errors=local_page(b,instrument(source))
  row=p.evaluate('k=>contactFixture(k)',kind)
  assert not errors and row['travel'],errors
  row['expected']='player' if kind=='visible-only' else None
  row['pass']=row['owner']==row['expected']
  print(kind,row['owner'],row['pass'],*[round(row['travel'][k],5) for k in ['from','to','dot','distance']],flush=True)
  results.append(row);p.close()
  args.output.write_text(json.dumps(results,indent=1))
 b.close()
sys.exit(int(not all(r['pass'] for r in results)))
