"""Measure the animated chest skin and both chest reference frames. Changes no pose data."""
from pathlib import Path
folder=Path(__file__).resolve().parent
exec((folder/'ground_probe.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST+="""
window.measureTorso=()=>{
 const h=humanBodies.player,b=h.body,g=b.geometry,pos=n=>wp(b.skeleton.getBoneByName(n));
 const upper=pos('Spine2'),middle=pos('Spine1'),neck=pos('Neck');
 if(!window.chestIndices){
  const list=[];
  for(let i=0;i<g.attributes.position.count;i++){
   const p=h.sampleVertex(i);
   if(Math.abs(p.x-upper.x)>.07||Math.abs(p.y-upper.y)>.045||p.z>upper.z-.035)continue;
   const names=Array.from({length:4},(_,j)=>[b.skeleton.bones[g.attributes.skinIndex.getComponent(i,j)].name,g.attributes.skinWeight.getComponent(i,j)]);
   if(names.filter(([n])=>n.startsWith('Spine')).reduce((s,[n,w])=>s+w,0)>.5)list.push(i);
  }
  window.chestIndices=list;
 }
 const surface=chestIndices.map(i=>h.sampleVertex(i));
 if(!surface.length)throw Error('No skin in test patch');
 const centroid=surface.reduce((a,p)=>a.add(p),new T.Vector3()).divideScalar(surface.length);
 const legacy=wp(player.bones.chest);
 return {ms:sim-startGround,low:actors.player.low||0,pitch:cameraLookTarget,
  legacy:arr(legacy),mid:arr(middle),upper:arr(upper),neck:arr(neck),surface:arr(centroid),n:surface.length,
  minY:Math.min(...surface.map(p=>p.y)),maxY:Math.max(...surface.map(p=>p.y)),
  legacyGap:centroid.distanceTo(legacy),upperGap:centroid.distanceTo(upper)};
};
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 p,errors=local_page(b,instrument(source))
 p.evaluate('a=>groundSetup(a)',dict(x=.02,z=-.42,speed=0,crouch=0))
 rows=[]
 for t in range(0,2401,40):
  if t:p.evaluate('t=>groundAdvance({until:t,hand:"glove"})',t)
  s=p.evaluate('measureTorso()');rows.append(s)
  if t%200==0:print(t,s['n'],*[round(s[k][1],3) for k in ['legacy','upper','surface']],flush=True)
  if t==200:p.keyboard.down('c')
  if t==1400:p.keyboard.up('c')
 assert not errors,errors
 args.output.write_text(json.dumps(rows,indent=1))
 b.close()
