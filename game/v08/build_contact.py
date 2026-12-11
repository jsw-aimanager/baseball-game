"""Build a standalone 0.8 development candidate with visible contact authority."""
import argparse
import base64
from pathlib import Path
import re
import subprocess
import sys
import tempfile

here=Path(__file__).resolve().parent
game=here.parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--output',type=Path,default=here/'캐치볼-0.8-포구판정-후보.html')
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
human=one(human,"    const handVertices = [], soleVertices", """    const visibleGrip = new T.Object3D();
    visibleGrip.name = 'Visible right-hand ball center';
    visibleGrip.position.copy(bindHands.Right.socket);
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
human=one(human,"return {pose, root, body, arms, metrics, handContact};",
 "return {pose, root, body, arms, metrics, handContact, visualGlove, visiblePocket:visualPocket, visibleGrip, leftWrist:byName.LeftHand, leftShoulder:byName.LeftArm, barePalm:bindHands.Right.palm};")
html=one(html,find[0],"import {makeHuman} from 'data:text/javascript;base64,"+base64.b64encode(human.encode()).decode()+"';")

head,script=html.rsplit('<script type="module">',1)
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
head=one(head,"<h1>캐치볼 0.7.3.1</h1>","<h1>캐치볼 0.8 · 판정 후보</h1>")
head=one(head,"<small>CATCHBALL / 0.7.3.1</small>","<small>CATCHBALL / 0.8 CONTACT LAB</small>")
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_text(head+'<script type="module">'+script,encoding='utf-8')
