"""Test-only 2ms flight segments across the opening of a real, optionally moving glove.
Insert the ball after the recorded pose is settled. No game code reimplements contact."""
from pathlib import Path
import sys,json
folder=Path(__file__).resolve().parent
runner=folder.parent/'verify_contact.py'
exec(runner.read_text().split('with sync_playwright() as api:')[0].replace('Path(__file__)','runner'))
hook=' if(distance<.65&&ticks'
assert source.count(hook)==1
source=source.replace(hook,"""
 if(side==='player'&&window.sliceState){
  const old=window.sliceState;
  const depth=(p,o,n)=>p.clone().sub(o).dot(n);
  const now=socket.position;
  const s0=depth(ball.prev,old.s,old.n),s1=depth(ball.p,now,normal);
  const relStart=ball.prev.clone().sub(old.s),relEnd=ball.p.clone().sub(now);
  window.row={from:s0,to:s1,fromNow:depth(ball.prev,now,normal),toOld:depth(ball.p,old.s,old.n),gap:distance,
    closest:depth(closest,now,normal),relativeGap:new T.Line3(relStart,relEnd).closestPointToPoint(new T.Vector3(),true,new T.Vector3()).length(),
    ball:arr(ball.p),prev:arr(ball.prev),start:arr(old.s),socket:arr(now),normal:arr(normal),oldNormal:arr(old.n),
    dot:ball.v.dot(normal),delta:s1-s0,move:old.s.distanceTo(now),turn:old.n.angleTo(normal),radius,legal};
 }
"""+hook)
TEST="""
window.prepareSlice=()=>{
 window.__contactTest=true;
 window.sliceState=null;window.row=null;
 document.getElementById('session-seed').value='15';
 start();clock=()=>sim;last=sim;accumulator=0;readyAt=Infinity;
 for(let i=0;i<44;i++)step(.002);
};
window.runSlice=({depth,speed,tangent,slip,moving,offset})=>{
 for(let i=0;i<(moving?47:45)+offset;i++)step(.002);
 const old=contactFrame('player'),normal=old.normal.clone();
 const along=new T.Vector3(1,0,0).cross(normal).normalize();
 const side=normal.clone().cross(along).normalize();
 const center=old.position.clone();
 window.sliceState={s:center,n:normal};
 const handStart=sim;
 ball.owner=null;ball.attachment=null;ball.phase='flight';ball.lastThrower='partner';
 ball.releaseTick=ticks;ball.releasedAt=sim;ball.params=settings('partner');
 ball.p.copy(center).addScaledVector(normal,depth*.001).addScaledVector(along,tangent*.001).addScaledVector(side,slip*.001);
 ball.prev.copy(ball.p);ball.v.copy(normal).multiplyScalar(speed);
 ball.w=[0,0,0];ball.q=[0,0,0,1];trace.length=0;
 step(.002);
 return {...window.row,owner:ball.owner,hit:trace.find(e=>e.type==='pocket-contact')||null,tick:ticks,dt:sim-handStart};
};
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());p,errors=local_page(b,instrument(source))
 results=[]
 for moving in [0,1]:
  for offset in ([0,20,56] if moving else [0]):
   for slip,tangent in [(0,0),(0,45),(0,-45),(76,0)]:
    for depth,speed in [(-21,-14),(-21,14),(21,14),(21,-14),(1,-14),(-1,-14),(-38,-1),(38,-1),(85,-27),(0,-1)]:
     p.evaluate('prepareSlice()')
     if moving:p.keyboard.down('c');p.keyboard.down('ArrowDown')
     cfg=dict(depth=depth,speed=speed,tangent=tangent,slip=slip,moving=moving,offset=offset)
     row=p.evaluate('cfg=>runSlice(cfg)',cfg)
     if moving:p.keyboard.up('ArrowDown');p.keyboard.up('c')
     assert not errors and row.get('dt')==2 and 'gap' in row,errors
     row['cfg']=cfg
     assert (row['owner']=='player')==bool(row['hit'])
     results.append(row)
   args.output.write_text(json.dumps(results,separators=(',',':')))
   block=results[-40:]
   print(moving,offset,len(results),'caught',sum(bool(v['hit']) for v in block),
     'rear',sum(bool(v['hit']) and max(v['from'],v['to'])<-.0001 for v in block),
     'move mm',round(block[0]['move']*1000,2),'turn',round(block[0]['turn'],4),flush=True)
 b.close()
