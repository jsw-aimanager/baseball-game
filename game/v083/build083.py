from pathlib import Path
from hashlib import sha1
import base64
src=Path('game/캐치볼-0.8.2.html').read_bytes().replace(b'\r\n',b'\n')
assert sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()=='cd198ec11b070c0cc7a271953579a4732ea3f695'
s=src.decode()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
s=s.replace('0.8.2 · 공력 비교','0.8.3').replace('0.8.2 AERO','0.8.3　/　FIELD SESSION').replace('공력 비교 · 0.8.2','공력 비교 · 0.8.3')
edit('alignment=dot(n,localDirection)','alignment=n[0]*localDirection[0]+n[1]*localDirection[1]+n[2]*localDirection[2]')
edit('const weight=measured?Math.exp(-Math.pow((alignment-.2)/.25,2))/samples.length:Math.exp(-Math.pow((alignment-.2)/.25,2))*sample.weight/totalWeight;',"""const u=(alignment-.2)*4, responseWeight=Math.exp(-(u*u));
        const weight=measured?responseWeight/samples.length:responseWeight*sample.weight/totalWeight;""")
edit('tau=.16,decay','tau=(m.vx===0&&m.vz===0)?.105:((m.vx0||0)*m.vx+(m.vz0||0)*m.vz<0?.125:.16),decay')
edit('bob=keys.size?.006*Math.sin(phase*Math.PI*2):0','bob=quiet083.checked?0:.006*Math.min(1,Math.hypot(f.vx,f.vz)/2.4)*Math.sin(phase*Math.PI*2)')
edit('if(low>.25)normal.add',"""if(side==='player'&&!action&&!a.reflex&&low<.16&&ball.owner==='partner'&&!actors.partner.action){
   const weight=smooth(Math.min(1,Math.hypot(f.vx,f.vz)/1.65))*(1-low/.16);
   const beat=Math.sin((footState.get(player)?.phase||0)*Math.PI*2);
   target.lerp(chest.clone().add(new T.Vector3(.265,-.26,-.18-.085*beat).applyQuaternion(r.root.quaternion)),weight);
  }
if(low>.25)normal.add""")
arm=s.split('import {makeHuman} from \'data:text/javascript;base64,')[1].split("'")[0]
t=base64.b64decode(arm).decode()
assert 'Math.abs(asset.positions[3 * v]) > .28' in t
t=t.replace('Math.abs(asset.positions[3 * v]) > .28','Math.abs(asset.positions[3 * v]) > .155')
t=t.replace('if (swing) swing.age+=dt;',"""if (swing?.moving && swing.age<swing.time*.7 && (speed<.8 || gaitDirection.dot(swing.to.clone().sub(at(restFoot(swing.side))))<-.04)) {
            // Only redirect the airborne foot, never slide the support anchor.
            const settle=at(restFoot(swing.side));
            swing.to.add(settle.sub(swing.to).clampLength(0,dt*1.45));
        }
        if (swing?.moving && speed>1.1) {
            const hold=sides[1-swing.index];
            const lag=anchor[hold].distanceTo(at(restFoot(hold)));
            const deadline=Math.max(dt,(.49-lag)/Math.max(speed,instantaneous,1));
            const remaining=Math.max(0,swing.time-swing.age);
            if(remaining>deadline) swing.age+=Math.min(remaining-dt,dt*(remaining/deadline-1));
            const projected=at(restFoot(swing.side)).addScaledVector(gaitDirection,Math.min(.46,speed*(Math.min(remaining,deadline)+.043)));
            swing.to.add(projected.sub(swing.to).clampLength(0,dt*2.8));
        }
        if (swing) swing.age+=dt;""")
edit(arm,base64.b64encode(t.encode()).decode())
edit("shortDelivery:side==='player'&&power<=.45","shortDelivery:side==='player'&&(power<=.45||Math.hypot(feet(sim).vx,feet(sim).vz)>1.3)")
# Use the same 2.4 m/s travel and root origin as pursuit. Keep hand reach unchanged.
edit('ad/2.6+.25<flat/2.4','ad/2.4+.25<Math.hypot(ball.p.x-f.x,ball.p.z+f.z-.15)/2.4')
# The swept segment ends at the floor. Its approach is pre-impact.
edit("incoming=ball.v.dot(normal)<-.01","incoming=(ball.phase==='bounce'&&ball.p.y===BallPhysics.R&&ball.prev.y>BallPhysics.R?ball.prevVelocity:ball.v).dot(normal)<-.01")
edit("const eye6=()=>", """const quiet083=document.createElement('input'),bobLabel083=document.createElement('label');
quiet083.type='checkbox';quiet083.style.width='auto';bobLabel083.append(quiet083,' 보행 시 시점 흔들림 끄기');cfg.append(bobLabel083);
try{quiet083.checked=localStorage.getItem('catch083.steady')==='1'}catch{}
quiet083.onchange=()=>{try{localStorage.setItem('catch083.steady',quiet083.checked?'1':'0')}catch{}};
const eye6=()=>""")
edit("const tex=new T.CanvasTexture(atlas);","""const grain083=repeatableFieldRandom();
for(let i=0;i<14500;i++){ac.fillStyle=grain083()<.5?'#63301912':'#ffffff54';ac.fillRect(grain083()*512,grain083()*256,1,1)}
ballMesh.material.roughness=.83;
ballMesh.material.emissive.setHex(0x191710);
const tex=new T.CanvasTexture(atlas);""")
edit("'#364e36' : '#455e3c'","'#284e40' : '#355c46'")
edit('i<32000','i<56000')
edit('sun.castShadow=true;',"""sun.castShadow=true;sun.shadow.normalBias=.012;sun.shadow.bias=-.00008;
renderer.shadowMap.type=T.PCFSoftShadowMap;""")
edit('0xa34242);player.root','0xb84236);player.root')
edit('const cross=document.createElement',"""for(const human of Object.values(humanBodies)){
 human.visualGlove.traverse(o=>{if(o.isMesh&&o.material?.isMeshStandardMaterial){o.material.roughness=.68}});
}
const cross=document.createElement""")
edit("document.body.append(cross);","document.body.append(cross);cross.style.transform='translate(-50%,-50%)';")
edit("function readHop(r){","function readHop(r){stats083.calls++;")
edit("state=BallPhysics.flightStep(state,dt,{...ball.params","stats083.steps++;state=BallPhysics.flightStep(state,dt,{...ball.params")
edit("function reflexPath(windowMs){","function reflexPath(windowMs){stats083.calls++;")
edit("state=BallPhysics.flightStep(state,.002,{...ball.params","stats083.steps++;state=BallPhysics.flightStep(state,.002,{...ball.params")
edit('window.V06={humanBodies',"""const stats083={calls:0,steps:0};
window.V06={stats083,humanBodies""")
edit("if(type==='start')clearReleaseReadouts();else if(type==='release')showReleaseReadout(data);","""if(type==='start'){stats083.calls=stats083.steps=0;last083=null;clearReleaseReadouts()}else if(type==='release'){last083={side:data.side,v:[...data.v],q:[...ball.q],w:[...data.w],params:{...ball.params}};showReleaseReadout(data)}""")
edit('updateProjectionForViewport();renderer.render(scene6,camera)',"""updateProjectionForViewport();hud083();
 const signature=menuState+'|'+viewportWidth+'|'+viewportHeight+'|'+viewportFov+'|'+shadowMode.value;
 if(menuState==='play'||lastView083!==signature){renderer.render(scene6,camera);lastView083=signature}""")
edit('// Chorded mouse buttons',Path('field083.js').read_text('utf-8-sig')+'\n// Chorded mouse buttons')
Path('game/캐치볼-0.8.3.html').write_bytes(s.encode())
