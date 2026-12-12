"""Render the actual meshes in a diagnostic pocket-aligned camera at a controlled start.
Read visible leather depth relative to the socket. This does not define the gameplay gate."""
from pathlib import Path
import base64
folder=Path(__file__).resolve().parent
exec((folder/'slices.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST+="""
window.measurePlane=(depth,slip)=>{
 const f=contactFrame('player'),h=humanBodies.player,origin=f.position,n=f.normal;
 const up=new T.Vector3(1,0,0).cross(n).normalize(),side=n.clone().cross(up).normalize();
 const points=[];
 h.visualGlove.traverse(m=>{
   if(!m.isMesh||!m.visible)return;
   const p=new T.Vector3();
   for(let i=0;i<m.geometry.attributes.position.count;i++){
    m.getVertexPosition(i,p);m.localToWorld(p);p.sub(origin);
    points.push([p.dot(side),p.dot(up),p.dot(n)]);
   }
 });
 player.root.visible=true;const mesh=ballMesh;
 mesh.visible=true;
 mesh.position.copy(origin).addScaledVector(n,depth*.001).addScaledVector(side,slip*.001);
 const snapshots={};
 for(const [name,axis] of [['edge',up],['front',n],['side',side]]){
  const cam=new T.PerspectiveCamera(34,innerWidth/innerHeight,.005,50);
  cam.position.copy(origin).addScaledVector(axis,.55);
  cam.up.copy(name==='edge'?n:up);cam.lookAt(origin);
  cam.layers.enable(1);arms.visible=false;
  renderer.render(scene6,cam);
  snapshots[name]=renderer.domElement.toDataURL('image/png').split(',')[1];
 }
 return {points,snapshots,normal:arr(n),origin:arr(origin),ball:arr(mesh.position)};
};
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());p,errors=local_page(b,instrument(source))
 p.evaluate('prepareSlice()')
 info={}
 for name,d,x in [('outside',-41,-110),('behind',-45,-54),('front',45,-54)]:
  v=p.evaluate('a=>measurePlane(...a)',[d,x])
  for view,png in v.pop('snapshots').items():
   (args.output.parent/f'{args.output.stem}-{name}-{view}.png').write_bytes(base64.b64decode(png))
  pts=v.pop('points')
  info[name]=v
 assert not errors,errors
 stats={}
 for radius in [10,20,40,60,80,120,240]:
  local=sorted(z*1000 for x,y,z in pts if x*x+y*y<=(radius/1000)**2)
  if not local:continue
  stats[radius]=[len(local),local[0],local[len(local)//2],local[-1]]
 print(stats)
 args.output.write_text(json.dumps(dict(poses=info,stats=stats),indent=1))
 b.close()
