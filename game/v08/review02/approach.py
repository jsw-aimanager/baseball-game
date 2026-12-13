"""Begin OUTSIDE the 75 mm zone. Approach laterally from either side of the plane."""
from pathlib import Path
folder=Path(__file__).resolve().parent
exec((folder/'slices.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST=TEST.replace('tangent,slip,moving,offset','tangent,slip,moving,offset,lateral')
TEST=TEST.replace('multiplyScalar(speed);','multiplyScalar(speed).addScaledVector(side,-Math.sign(slip)*lateral);')
TEST=TEST.replace(' step(.002);\n return {...window.row',""" const samples=[];
 for(let k=0;k<12;k++){
   const pre=contactFrame('player');
   window.sliceState={s:pre.position.clone(),n:pre.normal.clone()};
   step(.002);
   samples.push({...window.row,ms:sim-handStart,owner:ball.owner});
   if(ball.owner)break;
 }
 return {samples,...window.row""")
assert 'const samples=[]' in TEST
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 out=[]
 for moving in [0,1]:
  for sign in [-1,1]:
   for lateral in [7,14,30]:
    for depth,speed in [(-41,-1),(-21,-1),(-10,-1),(21,-1),(41,-1),(21,1),(-21,1),(90,-14),(120,-25)]:
     cfg=dict(depth=depth,speed=speed,tangent=0,slip=sign*110,lateral=lateral,moving=moving,offset=0)
     p,errors=local_page(b,instrument(source))
     p.evaluate('prepareSlice()')
     if moving:p.keyboard.down('c');p.keyboard.down('ArrowDown')
     row=p.evaluate('cfg=>runSlice(cfg)',cfg)
     if moving:p.keyboard.up('ArrowDown');p.keyboard.up('c')
     assert not errors and row['samples'],errors
     row['cfg']=cfg
     first=row['samples'][0]
     assert sum((a-b)**2 for a,b in zip(first['prev'],first['start']))>.075**2
     row['allRear']=all(max(s['from'],s['to'])< -1e-9 for s in row['samples'])
     out.append(row);p.close()
    args.output.write_text(json.dumps(out,separators=(',',':')))
    block=out[-9:]
    print(len(out),moving,sign,lateral,'hits',sum(bool(v['hit']) for v in block),
       'rear',sum(bool(v['hit']) and v['allRear'] for v in block),flush=True)
 b.close()
sys.exit(int(any(r['allRear'] and r['hit'] for r in out)))
