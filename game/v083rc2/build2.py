from pathlib import Path
import hashlib
s=Path('game/캐치볼-0.8.3.html').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(s).hexdigest()=='56421ac92132ac5ba84e65763c0ef73fef0bd4f5765335d214c6fe0cf27bafc7'
s=s.decode().replace('0.8.3　/　FIELD','0.8.3 RC2　/　FIELD').replace('캐치볼 0.8.3</title>','캐치볼 0.8.3 RC2</title>')
at='const arms=humanBodies.player.arms;'
assert s.count(at)==1
s=s.replace(at,at+"""
// These opaque skins already disable culling. Supply a local sort centre
// so Three need not CPU-skin every vertex to initialise transparent sorting.
for(const mesh of [arms,humanBodies.player.body,humanBodies.partner.body]){
 if(!mesh.frustumCulled && !mesh.material.transparent)
   mesh.boundingSphere=new T.Sphere(new T.Vector3(0,1,0),3);
}
""")
import base64
arm=s.split("import {makeHuman} from 'data:text/javascript;base64,")[1].split("'")[0]
t=base64.b64decode(arm).decode()
at="tri.every((v, k) => arm.test(names[k]) && Math.abs(asset.positions[3 * v]) > .155)"
assert t.count(at)==1
t=t.replace(at,"names.every(name => !/Head|Eye|Neck|Jaw/.test(name))")
# Close the first-person shirt at the collar using the same skinned ring.
# Only the FP index changes. The visible glove and hand sockets are untouched.
import json
asset=json.loads(Path("game/v0731/mpfb-player.json").read_text("utf8"))
names=[asset['joints'][i][0] for i in asset['skinIndex'][::4]]
boundary=set()
for i in range(0,len(asset['faces']),3):
 tri=asset['faces'][i:i+3]
 if any(names[v] in ('Head','Neck') for v in tri):continue
 for x,y in zip(tri,tri[1:]+tri[:1]):
  if (y,x) in boundary:boundary.remove((y,x))
  else:boundary.add((x,y))
edge=dict(boundary)
assert len(edge)==len(boundary)==53 and all(names[x]=='Spine2' for x in edge)
ring=[min(edge)]
while edge[ring[-1]]!=ring[0]:
 ring.append(edge[ring[-1]])
 assert len(ring)<=len(edge)
assert len(ring)==53
cap=[v for i in range(1,len(ring)-1) for v in (ring[0],ring[i+1],ring[i])]
Path('cap2.json').write_text(json.dumps(cap))
t=t.replace('const bodyIndex =','foreground.push(...'+json.dumps(cap)+');\nconst bodyIndex =')
# Maintain clearance only once the throw has left the visible hand.
needle="            const shoulder = byName[side+'Shoulder'];"
assert t.count(needle)==1
t=t.replace(needle,"""            if(right && !coupled && released && !fieldGoal){
                const anterior=vec(0,0,-1).applyQuaternion(yaw);
                const delta=handGoal.clone().sub(p(byName.Spine2));
                const across=Math.abs(delta.dot(vec(1,0,0).applyQuaternion(yaw)));
                const guard=(1-ease(across,.14,.26))*(1-ease(Math.abs(delta.y),.27,.48));
                const deficit=Math.max(0,.275-delta.dot(anterior));
                handGoal.addScaledVector(anterior,guard*deficit);
                pole.z-=guard*1.2;
            }
"""+needle)
s=s.replace('.265,-.26,-.18-.085*beat','.31,-.22,-.255-.055*beat')
s=s.replace(arm,base64.b64encode(t.encode()).decode())
at='// Chorded mouse buttons'
s=s.replace(at,"""// Submit program compilation after the menu is painted. Never wait for it
// before enabling input, and skip if the user has already started playing.
requestAnimationFrame(()=>requestAnimationFrame(()=>{
 if(running||menuState!=='home'||!renderer.extensions.has('KHR_parallel_shader_compile'))return;
 renderer.compileAsync(scene6,camera).catch(()=>{});
}));
"""+at)
s=s.replace('updateProjectionForViewport();hud083();',"""updateProjectionForViewport();
// Narrow the clipping interval only for the low first-person pose.
// No change to the optical centre, gaze, FOV or contact transform.
const near083=(!inspect&&actors.player.low>.04&&cameraLook>.45)?.005:.025;
if(camera.near!==near083){camera.near=near083;camera.updateProjectionMatrix()}
hud083();""")
Path('game/캐치볼-0.8.3-RC2.html').write_bytes(s.encode())
