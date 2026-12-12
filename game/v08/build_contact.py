"""Build a standalone 0.8 development candidate with visible contact authority."""
import argparse
import json
import base64
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import field_recovery

here=Path(__file__).resolve().parent
game=here.parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--output',type=Path,default=here/'catchball-0.8.1.html')
args=p.parse_args()
if args.output.resolve().parent==game or args.output.suffix.lower()!='.html':
    p.error('Use a separate .html output outside the published game folder')

with tempfile.TemporaryDirectory() as tmp:
    source=Path(tmp)/'audit.html'
    subprocess.run([sys.executable,str(game/'v0731/build.py'),'--output',str(source)],check=True)
    html=source.read_text(encoding='utf-8')

def one(s,old,new):
    if s.count(old)!=1: raise ValueError('Expected unique audited anchor: '+old[:110])
    return s.replace(old,new,1)

# Keep the original audited Three + MPFB imports. Change the equipped glove
# transform inside that same skin module, then reuse it for the world socket.
find=re.search(r"import \{makeHuman\} from 'data:text/javascript;base64,([^']+)';",html)
if not find:raise ValueError('Missing embedded skin')
human=base64.b64decode(find[1]).decode('utf-8')
human=one(human,"    const handVertices = [], soleVertices", """    // Standing chest in receiver rig units, independent of spine animation.
    const chestAim = new T.Object3D();
    chestAim.name = 'Standing chest';
    chestAim.position.set(0,1.33,0);
    rig.root.add(chestAim);
    const visibleGrip = new T.Object3D();
    visibleGrip.name = 'Visible right-hand ball center';
    const {direction:yGrip,palm:zGrip,socket:gripOffset}=bindHands.Right;
    const xGrip=yGrip.clone().cross(zGrip).normalize();
    visibleGrip.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(xGrip,yGrip,zGrip));
    gripOffset.set(0,0,0).addScaledVector(xGrip,-.02817).addScaledVector(yGrip,.096).addScaledVector(zGrip,.0465);
    visibleGrip.position.copy(gripOffset);
    byName.RightHand.add(visibleGrip);
    visualGlove.name = 'Visible glove mesh and pocket';
    visualPocket.name = 'Visible glove ball center';
    byName.LeftHand.add(visualGlove);
    const gloveBind = bindHands.Left.mount.clone().invert();

    const handVertices = [], soleVertices""")
a=human.index("        const displacement = p(byName.LeftHand)")
b=human.index("        visualGlove.scale.copy(rig.glove.scale);",a)
human=human[:a]+"""        visualGlove.position.copy(rig.glove.position).applyQuaternion(gloveBind);
        visualGlove.quaternion.copy(gloveBind).multiply(rig.glove.quaternion);
"""+human[b:]
human=one(human,"    const sampleVertex = i =>", """    const handSet=new Set(handVertices), handFaces=[];
    for(let i=0;i<asset.faces.length;i+=3){
        const tri=asset.faces.slice(i,i+3);
        if(tri.every(v=>handSet.has(v)))handFaces.push(...tri);
    }
    const sampleVertex = i =>""")
human=one(human,"return {pose, root, body, arms, metrics, handContact};",
 "return {pose, root, body, arms, metrics, handContact, chestAim, handVertices,handFaces,sampleVertex,visualGlove, visiblePocket:visualPocket, visibleGrip, leftWrist:byName.LeftHand, leftShoulder:byName.LeftArm, barePalm:bindHands.Right.palm};")
human=one(human,'function pose({dt, phase','function pose({dt, handCm=null, phase')
anchor='.addScaledVector(socket.clone().applyQuaternion(handQ),-rig.root.scale.x);'
human=one(human,anchor,anchor+'''
                if(handCm && phase>0){
                    const [x,y,z]=handCm;
                    handGoal.addScaledVector(vec(x,y,-z).applyQuaternion(yaw),.01*envelope(phase,.2,.49,.56,.8));
                }''')
human=field_recovery.rig(human,one)
html=one(html,find[0],"import {makeHuman} from 'data:text/javascript;base64,"+base64.b64encode(human.encode()).decode()+"';")

head,script=html.rsplit('<script type="module">',1)
# Sample once during partner preparation. No retargeting after this read.
script=one(script,"aimTarget=wp(player.bones.chest);",
           "aimTarget=wp(humanBodies.player.chestAim);")
script=one(script,"gripGoal:ball.owner===side&&ball.attachment==='bare'?ball.p:null,",
  "gripGoal:action?.kind==='extract'||(ball.owner===side&&ball.attachment==='bare')?wp(a.rig.grip):null,")
# Remove game-state transactions from the legacy pose proposal; group those
# behind a finished visible pose in the same fixed simulation tick.
a=script.index(" if(action?.kind==='extract'&&ball.owner===side&&ball.attachment==='glove'&&age>=.20)")
b=script.index("\n const held=",a)
script=script[:a]+script[b:]
a=script.index(" if(action?.kind==='extract'&&age>1.15&&ball.attachment==='glove'){")
b=script.index("\n}\nlet aiPicking",a)
script=script[:a]+script[b:]
script=one(script,"let aiPicking=0,aiPickHand=", (here/'contact-authority.js').read_text(encoding='utf-8')+"\nlet aiPicking=0,aiPickHand=")
script=one(script,"if(ticks%4===0){updateRig('player',h*4);updateRig('partner',h*4)}",
  "if(ticks%4===0||humanPoseTime<0)syncVisibleStep(h);")
a=script.index(" if(ball.owner){const a=actors[ball.owner],r=a.rig,act=a.action;")
b=script.index("\n ball.prev.copy(ball.p);",a)
script=script[:a]+""" if(ball.owner){
  ball.p.copy(carryInFrame(contactFrame(ball.owner,ball.attachment)));
  ball.prev.copy(ball.p);return;
 }"""+script[b:]
# Only consecutive overlapping airborne segments of this release can share a rejection.
script=one(script,"a.lastChest=null;a.pickForm=0","a.lastChest=null;a.pickForm=0;a.rearOverlap=null")
script=one(script," let wantsAIPick=false;", """
 const startDepth = !ball.owner && (ball.phase==='flight'||ball.phase==='bounce')
  ? {player:pocketStartDepth('player'),partner:pocketStartDepth('partner')} : null;
 let wantsAIPick=false;""")
script=one(script,"const legal=ball.phase==='rest'?!!request:incoming&&ball.v.length()>.05;",
 """const frontEntry = !startDepth || request?.hand==='bare' ||
  (ball.phase!=='flight'&&ball.phase!=='bounce') ||
  allowsPocketEntry(actors[side],startDepth[side],distance,radius);
 const legal=ball.phase==='rest'?!!request:frontEntry&&incoming&&ball.v.length()>.05;""")
script=one(script,"socket=wp(request?.hand==='bare'?r.grip:r.pocket),segment=",
  "socket=contactFrame(side,request?.hand),segment=")
script=one(script,"segment.closestPointToPoint(socket,true,new T.Vector3()),distance=closest.distanceTo(socket),normal=r.normal()",
  "segment.closestPointToPoint(socket.position,true,new T.Vector3()),distance=closest.distanceTo(socket.position),normal=socket.normal")
script=one(script,"shoulder:arr(wp(r.bones.Lupper_arm)),wrist:arr(wp(r.bones.Lhand)),target:actors[side]",
  "shoulder:arr(wp(humanBodies[side].leftShoulder)),wrist:arr(wp(humanBodies[side].leftWrist)),target:actors[side]")
script=one(script,"socket:arr(socket),p:arr(ball.p),normal:arr(normal)",
  "socket:arr(socket.position),p:arr(ball.p),normal:arr(normal)")
script=one(script,"pocket:arr(socket),p:arr(ball.p)});catchBall",
  "pocket:arr(socket.position),p:arr(closest),authority:request?.hand==='bare'?'visible-hand':'visible-pocket'});ball.p.copy(closest);catchBall")
script=one(script,"actor.holdFrom=wp(hand==='bare'?actor.rig.grip:actor.rig.pocket);actor.heldAt=sim;const socket=hand==='bare'?actor.rig.grip:actor.rig.pocket;ball.heldOffset=ball.p.clone().sub(wp(socket)).applyQuaternion(socket.getWorldQuaternion(new T.Quaternion()).invert());",
  "const frame=contactFrame(side,hand);actor.holdFrom=frame.position.clone();actor.heldAt=sim;ball.heldOffset=ball.p.clone().sub(frame.position).applyQuaternion(frame.orientation.clone().invert());")
script=one(script,"const r=player,pocket=wp(r.pocket),offset=pocket.clone().sub(wp(r.bones.Lhand)),plan=",
  "const r=player,body=humanBodies.player,pocket=contactFrame('player').position,offset=pocket.clone().sub(wp(body.leftWrist)),plan=")
script=one(script,"shoulder:arr(wp(r.bones.Lupper_arm)),handOffset:arr(offset)",
  "shoulder:arr(wp(body.leftShoulder)),handOffset:arr(offset)")
script=one(script,"sim=0;last=0;accumulator=0;ticks=0;","sim=0;humanPoseTime=-1;last=0;accumulator=0;ticks=0;")
script=one(script,"eye:arr(eye6()),pocket:arr(wp(player.pocket))",
  "eye:arr(eye6()),pocket:arr(contactFrame('player').position)")
script=one(script,"updateProjectionForViewport();poseHumans();renderer.render",
  "updateProjectionForViewport();renderer.render")
head=one(head,"<title>캐치볼 0.7.3.1</title>","<title>캐치볼 0.8 · 포구판정 후보</title>")
head=one(head,"<h1>캐치볼 0.7.3.1</h1>","<h1>캐치볼 0.8.1 · 검수 스냅샷</h1>")
head=one(head,"<small>CATCHBALL / 0.7.3.1</small>","<small>CATCHBALL / 0.8.1 CONTACT LAB</small>")
presets={d['preset']:d for d in (json.loads((here/name).read_text(encoding="utf8")) for name in ["포심 그립.json","투심 그립.json"])}
editor=one((here/'grip.js').read_text(encoding='utf8'),'GRIP_PRESETS',json.dumps(presets,ensure_ascii=False))
head+=(here/'grip.html').read_text(encoding='utf8')
script=one(script,'function contactFrame(',editor+'\nfunction contactFrame(')
script=one(script,'function start(){resetRun();','function start(){gripEditor.reset();resetRun();')
script=one(script,'function catchBall(side,hand,kind){','function catchBall(side,hand,kind){gripEditor.reset();')
script=one(script,'ball.p.copy(carryInFrame(contactFrame(ball.owner,ball.attachment)));',
    'const frame=contactFrame(ball.owner,ball.attachment);ball.p.copy(carryInFrame(frame));ball.q=editedWorld(frame,actors[ball.owner].action)??ball.q;')
script=one(script,"updateProjectionForViewport();renderer.render","gripEditor.update();updateProjectionForViewport();renderer.render")
script=one(script,"if(action?.kind==='extract'){const from=", "if(action?.kind==='extract'&&!action.fromBare){const from=")
script=one(script,"if(e.target!==canvas)move(e)","if(menuState==='play'&&e.target!==canvas&&!e.target.closest?.('#editGrip,#gripDialog'))move(e)")
script=one(script,"kind:'extract',snapshot:d.snapshot","kind:'extract',fromBare:ball.attachment==='bare',snapshot:d.snapshot")
script=one(script,'ball.q=state.q;',"""ball.q=state.q;
 if(ball.recordGripStep){
  log('grip-first-step',{q:[...ball.q],v:arr(ball.v),p:arr(ball.p),h});
  ball.recordGripStep=false;
 }""")
head=one(head,"function startReturnCharge(e){","function startReturnCharge(e){if(window.V06?.snapshot.actions.player==='extract')return;")
# Place the standing receiving pocket at the upper chest. The offset follows
# the existing crouch blend and never reads distance or the incoming path.
script=one(script,"new T.Vector3(.02,0,-.30).applyQuaternion(r.root.quaternion)",
    "new T.Vector3(.02,side==='player'?.080:0,-.30).applyQuaternion(r.root.quaternion)")
head=one(head,"<title>캐치볼 0.8 · 포구판정 후보</title>","<title>캐치볼 0.8.1 · 검수 스냅샷</title>")
head=one(head,'function move(e){',(here/'pointer.js').read_text(encoding='utf8')+'\nfunction move(e){')
start=head.index('function move(e){')
end=head.index('canvas.onpointermove=move;',start)
movement=head[start:end].replace('e.movementX||0','dx').replace('e.movementY||0','dy')
movement=one(movement,"if(menuState!=='play'||!running)return;", """if(menuState!=='play'||!running)return;
 const [dx,dy]=lockMotion.delta(e);""")
head=head[:start]+movement+head[end:]
script=one(script,'function requestLock(){try{','function requestLock(){lockMotion.begin();try{')
script=one(script,"canvas.requestPointerLock()?.catch(e=>{msg","canvas.requestPointerLock()?.catch(e=>{lockMotion.failed();msg")
script=one(script,"catch(e){log('lock-error'","catch(e){lockMotion.failed();log('lock-error'")
script=one(script,"function updateRig(side,dt){",(here/'low-aim.js').read_text(encoding='utf8')+'\nfunction updateRig(side,dt){')
script=one(script,"target.lerp(ground,low);normal=side==='player'?viewDirection():forward.clone();",
 """if(side==='player'&&a.crouchOverride&&low>0&&!action){
    ground.y=lowReadyHeight(humanBodies.player,cameraLookTarget);
   }
   target.lerp(ground,low);normal=side==='player'?viewDirection():forward.clone();""")
head=one(head,"['speed','구속','km/h',40,180,1]", "['speed','평균 구속 · 100% 세기','km/h',40,180,1]")
a=head.index('pitchSettingsPanel.innerHTML=')
b=head.index('const pitchSettingControls=',a)
head=head[:a]+'''pitchSettingsPanel.innerHTML='<summary><span>기준 설정 · </span><span>나와 파트너의 투구 변수</span></summary><p>평균 구속은 100% 세기의 기준값입니다. 나는 좌클릭을 누른 시간에 따라 40~100%로 던지며 1초 이상 또는 집중 송구는 100%입니다. 파트너는 현재 82%로 던집니다. 각 세기에서 기준값에 세기를 곱한 후 편차를 적용합니다. 거리는 세기를 바꾸지 않습니다. 릴리스 위치는 화면 속 손이 결정하므로 위치 입력 세 칸은 잠겨 있습니다.</p>';
'''+head[b:]
# Use the same nominal aim for every gain. Apply the sampled vector only at release.
script=one(script,'const estimate=p;', 'const estimate={...p,...p.control.nominal};')
script=one(script,"prepareThrow('partner',.82)","prepareThrow('partner',partnerEffort)")
# Discard the legacy module's late override of the settings help.
a=script.index("pitchSettingsPanel.querySelector('p').textContent=")
b=script.index("fov.dispatchEvent(",a)
script=script[:a]+script[b:]
head=head.replace('rpm:randomGameRpm()', 'rpm:1500')
a=script.index('function conditions(side,power)')
b=script.index('function prepareThrow(',a)
script=script[:a]+(here/'control.js').read_text()+script[b:]
script=one(script,'sequence=0;hits=', 'sequence=0;pitchCounts.player=pitchCounts.partner=0;hits=')
script=one(script,'humanBodies[side].pose({','humanBodies[side].pose({handCm:action?.snapshot?.params.control?.sampled.handCm,')
script=one(script,'const yaw=Math.atan2(-direction.x,-direction.z),orientation=', 'direction=directed(direction,p);const yaw=Math.atan2(-direction.x,-direction.z),orientation=')
script=one(script,'dir=viewDirection(),rot=', 'dir=directed(viewDirection(),p),rot=')
script=field_recovery.simulation(script,one)
script=one(script,'function prepareThrow(side,power){',(here/'aim.js').read_text()+'function prepareThrow(side,power){')
script=one(script,"if(side==='player')direction=viewDirection();else{","if(side==='player')direction=crouchHeld||power<=.45?lockPlayerAim(p):viewDirection();else{")
script=one(script,'const delta=aimTarget.clone().sub(referenceRelease),','const delta=aimPlane(side,referenceRelease,aimTarget,p).sub(referenceRelease),')
script=one(script,"act.aimLocked=true;log('aim-lock'", "lockThrow(act);log('aim-lock'")
script=one(script,'  action.released=true;', "  if(side==='player')lockThrow(action);\n  action.released=true;")

# Inputs must not act on accumulated time preceding the physical key event.
if script.count('lookKeys.clear()')!=3: raise ValueError('Unexpected reset sites')
script=script.replace('lookKeys.clear()', 'timedInput.clear()')
script=one(script,'function step(h){sim+=h*1000;ticks++;',
    (here/'timed-input.js').read_text(encoding='utf-8')+'function step(h){sim+=h*1000;ticks++;timedInput.advance();')
script=one(script,'lookKeys.add(e.code)','timedInput.arrow(e,true)')
script=one(script,'lookKeys.delete(e.code)','timedInput.arrow(e,false)')
script=one(script,"requestPickup(e.code==='KeyQ'?'bare':'glove')","timedInput.pickup(e)")
script=one(script,"if(pick&&['KeyW','KeyA','KeyS','KeyD'].includes(e.code)){pick=null;log('pickup-cancel')}",
    "if(['KeyW','KeyA','KeyS','KeyD'].includes(e.code))timedInput.cancel();")
# Keep the score away from the held glove in the downward first-person view.
head=one(head, '</style><canvas', """
body[data-catchball-view=play].glove-look-down #scorebug {
 position:fixed; left:3vw; top:46px; right:auto;
}
</style><canvas""")
script=one(script,'gripEditor.update();updateProjectionForViewport();',
    """gripEditor.update();
 const hudClass=document.body.classList;
 const lowView=cameraLook>(hudClass.contains('glove-look-down')?.44:.52);
 hudClass.toggle('glove-look-down',!inspect&&ball.owner==='player'&&ball.attachment==='glove'&&lowView);
 updateProjectionForViewport();""")
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(head+'<script type="module">'+script,encoding='utf-8')
