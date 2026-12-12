"""Force overlap boundaries to test expiry only. These are not trajectories."""
from pathlib import Path
folder=Path(__file__).resolve().parent
exec((folder/'slices.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST+="""
window.boundaryTest=(mode)=>{
 prepareSlice();
 for(let i=0;i<44;i++)step(.002);
 const original=ticks;
 function sample(z,x,release,phase='flight'){
  const foot=contactFrame('player'),n=foot.normal.clone(),axis=new T.Vector3(1,0,0).cross(n).normalize();
  ball.owner=null;ball.attachment=null;ball.phase=phase;ball.lastThrower='partner';
  ball.releaseTick=release;ball.releasedAt=sim;ball.params=settings('partner');
  ball.p.copy(foot.position).addScaledVector(n,z).addScaledVector(axis,x);
  ball.prev.copy(ball.p);ball.v.copy(n).multiplyScalar(-14);
  ball.w=[0,0,0];ball.q=[0,0,0,1];trace.length=0;
  step(.002);
  return {owner:ball.owner,ticks,release,entry:trace.find(e=>e.type==='pocket-contact')||null};
 }
 const states=[sample(-.021,0,original)];
 if(mode==='exit')states.push(sample(.02,.18,original));
 if(mode==='restart'){
   prepareSlice();for(let i=0;i<45;i++)step(.002);
 }
 states.push(sample(.021,0,mode==='release'?ticks:original));
 return states;
}
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results={}
 for mode in ['overlap','exit','release','restart']:
  p,errors=local_page(b,instrument(source))
  r=p.evaluate('mode=>boundaryTest(mode)',mode)
  print(mode,[(v['ticks'],v['owner']) for v in r],flush=True)
  assert not errors and all(v['owner'] is None for v in r[:-1])
  assert r[-1]['owner']==(None if mode=='overlap' else 'player')
  results[mode]=r;p.close()
  args.output.write_text(json.dumps(results,indent=1))
 b.close()
