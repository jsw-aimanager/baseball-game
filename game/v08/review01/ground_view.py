"""Snapshot the finished visible bones and meshes at a scripted pickup attempt."""
from pathlib import Path
import os,json,base64
folder=Path(__file__).resolve().parent
exec((folder/'ground_probe.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST+="""
window.groundInspect=(hand,images)=>{
 const h=humanBodies.player, bones=h.body.skeleton.bones, by=Object.fromEntries(bones.map(b=>[b.name,b]));
 const frame=contactFrame('player',hand),points={},cameraSamples={},skin={},vertices=[];
 for(const k of ['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot']){
  let b=by[k];points[k]={p:arr(wp(b)),q:b.getWorldQuaternion(new T.Quaternion()).toArray(),local:b.quaternion.toArray()};
 }
 h.visualGlove.traverse(m=>{
  if(!m.isMesh||!m.visible)return;
  const p=new T.Vector3();
  for(let i=0;i<m.geometry.attributes.position.count;i++){
   m.getVertexPosition(i,p);m.localToWorld(p);vertices.push(p.clone())
  }
 });
 for(const [id,vs] of [['glove',vertices],['right',h.handVertices.map(i=>h.sampleVertex(i))]]){
  const low=vs.reduce((a,b)=>b.y<a.y?b:a);
  const nearest=vs.reduce((a,b)=>b.distanceTo(ball.p)<a.distanceTo(ball.p)?b:a);
  skin[id]={count:vs.length,min:arr(low),closest:arr(nearest),gap:nearest.distanceTo(ball.p)-BallPhysics.R};
 }
 const point=wp(by.Hips),eye=eye6();
 if(images){
  const rigs=[player,partner];for(const r of rigs)r.root.visible=true;
  ballMesh.visible=true;ballMesh.position.copy(ball.p);ballMesh.quaternion.fromArray(ball.q);
  for(const [name,offset] of [['side',[1.75,.16,-.08]],['front',[.07,.12,-2.15]],['eye',null]]){
   const cam=new T.PerspectiveCamera(offset?50:68,innerWidth/innerHeight,.02,100);
   if(offset){cam.layers.enable(1);cam.position.copy(point).add(new T.Vector3(...offset));cam.lookAt(point.clone().add(new T.Vector3(0,.08,-.13)))}
   else{cam.position.copy(eye);cam.rotation.order='YXZ';cam.rotation.set(-.89*cameraLookTarget,-cameraYaw,0)}
   arms.visible=!offset;
   renderer.render(scene6,cam);
   cameraSamples[name]={png:renderer.domElement.toDataURL('image/png').split(',')[1],ball:arr(ball.p.clone().project(cam)),hand:arr(frame.position.clone().project(cam))};
  }
 }
 return {time:sim-startGround,owner:ball.owner,eye:arr(eye),points,skin,cameraSamples,socket:arr(frame.position),pocket:arr(contactFrame('player').position),ball:arr(ball.p),legacy:arr(wp(hand==='bare'?player.grip:player.pocket))};
}
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 results={}
 for key,x in [('e',.02),('q',-.12)]:
  p,errors=local_page(b,instrument(source))
  p.evaluate('a=>groundSetup(a)',dict(x=x,z=-.42,speed=0,crouch=0))
  p.keyboard.down('ArrowDown');p.evaluate('groundAdvance({until:820,hand:"glove"})');p.keyboard.up('ArrowDown')
  p.keyboard.press(key)
  hand='bare' if key=='q' else 'glove'
  samples=[]
  for dt in [160,280,400,520,640,760,880,1000,1200,1500]:
   rows=p.evaluate('a=>groundAdvance(a)',dict(until=820+dt,hand=hand))
   last=bool(rows[-1]['owner']) or dt==1500
   rec=p.evaluate('a=>groundInspect(a.hand,a.last)',dict(hand=hand,last=last))
   for k,v in rec['cameraSamples'].items():
    args.output.with_name(args.output.stem+'-'+key+'-'+k+'.png').write_bytes(base64.b64decode(v.pop('png')))
   samples.append(rec)
   if last:break
  assert not errors,errors
  print(key,rec['time'],rec['owner'],rec['socket'],rec['legacy'],rec['skin'],flush=True)
  results[key]=samples
  p.close();args.output.write_text(json.dumps(results,indent=1))
 b.close()
