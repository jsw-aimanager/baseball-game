"""One real roll step against a test-translated visible skeleton. No edits to the ball solver.
Use an actual keyed pose and a non-pose tick. All translations are reversed before the next pose."""
from pathlib import Path
folder=Path(__file__).resolve().parent
runner=folder.parent/'verify_contact.py'
exec(runner.read_text().split('with sync_playwright() as api:')[0].replace('Path(__file__)','runner'))
setup=(folder.parent/'review01'/'ground_probe.py').read_text()
TEST=setup.split('TEST="""')[1].split('"""')[0]
anchor=' if(distance<.65&&ticks'
assert source.count(anchor)==1
source=source.replace(anchor,"""
 if(side==='player'&&window.slowArmed){
 const old=window.slowArmed;
 const selected=contactFrame(side,old.hand),disp=selected.position.clone().sub(old.socket);
 const surfaceVelocity=disp.clone().divideScalar(h);
 const delta=ball.v.clone().sub(surfaceVelocity);
 window.slowTrace={phase:ball.phase,request:request?.hand||null,normal:arr(normal),p:arr(ball.p),prev:arr(ball.prev),
    selected:arr(selected.position),actual:arr(socket.position),speed:ball.v.length(),omega:Math.hypot(...ball.w),
    v:arr(ball.v),radius,legal,incoming,distance,dot:ball.v.dot(normal),selectedDot:ball.v.dot(selected.normal),
    handVelocity:arr(surfaceVelocity),relative:arr(delta),relativeDot:delta.dot(selected.normal),
    beforeGap:ball.prev.distanceTo(old.socket),afterGap:ball.p.distanceTo(selected.position),
    selectedGap:ball.prev.distanceToSquared(ball.p)<1e-12?ball.p.distanceTo(selected.position):segment.closestPointToPoint(selected.position,true,new T.Vector3()).distanceTo(selected.position)};
 }
"""+anchor)
TEST+="""
window.preSlow=()=>{
 for(let i=0;i<480;i++)step(.002);
 while(ticks%4!==0)step(.002);
};
window.runSlow=({hand,speed,gap,mode})=>{
 const human=humanBodies.player,root=human.root;
 const saved=root.position.clone();
 const frame=contactFrame('player',hand);
 const horizontal=frame.normal.clone().setY(0).normalize();
 const d=horizontal.clone().multiplyScalar(-speed);
 ball.phase=speed?'rolling':'rest';ball.v.copy(d);
 ball.w=[d.z/BallPhysics.R,0,-d.x/BallPhysics.R];
 const initial=ball.p.clone();
 const goal=initial.clone().addScaledVector(horizontal,-gap);
 const shift=goal.clone().sub(frame.position);
 if(mode!=='native'){
   root.position.copy(root.parent.worldToLocal(wp(root).add(shift)));
   root.updateMatrixWorld(true);
 }
 const at=contactFrame('player',hand);
 window.slowArmed={hand,socket:at.position.clone()};window.slowTrace=null;
 step(.002);
 const result={...window.slowTrace,owner:ball.owner,attachment:ball.attachment,initial:arr(initial),
    native:arr(frame.position),shift:mode==='native'?[0,0,0]:arr(shift),inputNormal:arr(frame.normal),requestedSpeed:speed,
    events:trace.filter(e=>e.type.startsWith('pickup')||['catch','edge','pocket-contact'].includes(e.type))};
 window.slowArmed=null;root.position.copy(saved);root.updateMatrixWorld(true);
 return result;
};
window.decay=()=>{
 let v=[0,0,.06],w=[.06/BallPhysics.R,0,0],samples=[];
 for(let i=1;i<=500;i++){
  const next=SphereContact.roll(v,w,.002);v=next.v;w=next.w;
  samples.push({ms:i*2,speed:Math.hypot(...v),omega:Math.hypot(...w),phase:next.phase});
  if(next.phase==='rest')break;
 }
 return samples;
}
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());data=[]
 for key in ['e','q']:
  hand='glove' if key=='e' else 'bare'
  for mode in ['matched','cancel','none','far','native']:
   for speed in [0,.04,.06]:
    p,errors=local_page(b,instrument(source))
    p.evaluate('x=>groundSetup({x,z:-.42,speed:0,crouch:0})',.02 if key=='e' else -.12)
    if mode!='none':p.keyboard.press(key)
    p.evaluate('preSlow()')
    if mode=='cancel':p.keyboard.press('a')
    r=p.evaluate('a=>runSlow(a)',dict(hand=hand,mode=mode,speed=speed,gap=.12 if mode=='far' else .02))
    assert not errors and 'legal' in r and r['phase']==('rolling' if speed else 'rest'),(errors,r)
    r.update(key=key,mode=mode)
    if not data:args.output.with_suffix('.decay.json').write_text(json.dumps(p.evaluate('decay()')))
    print(key,mode,speed,r['request'],r['owner'],round(r['selectedGap'],5),round(r['distance'],5),round(r['dot'],5),r['legal'],flush=True)
    data.append(r);args.output.write_text(json.dumps(data,separators=(',',':')));p.close()
 b.close()
