"""Capture six named states and a keyboard locomotion sweep using the game's renderer."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
game = here.parent
sys.path.insert(0, str(game / "v0721/tests"))
from browser_setup import browser_launch

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("origin")
parser.add_argument("output", type=Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
source = (game / "캐치볼-0.7.3.1.html").read_text()
extension = """
const gates=new Map();
function gate(name,side) {
 if(gates.has(name))return;
 const body=humanBodies[side],r=actors[side].rig;
 if(!body.root.visible)return;
 const captureCamera=new T.PerspectiveCamera(46,innerWidth/innerHeight,.02,100);
 const relative=(x,y,z)=>new T.Vector3(x,y,z).applyQuaternion(r.root.quaternion).add(r.root.position);
 captureCamera.position.copy(relative(-2.8,1.52,-1.7));
 captureCamera.lookAt(relative(0,1.0,-.08));
 captureCamera.layers.enable(1);
 const firstCamera=new T.PerspectiveCamera(Number(fov.value),innerWidth/innerHeight,.02,100);
 firstCamera.position.copy(eye6());
 firstCamera.rotation.order='YXZ';
 firstCamera.rotation.set(-.89*cameraLook,-cameraYaw,0);
 const show=arms.visible;
 arms.visible=false;
 renderer.render(scene6,captureCamera);
 const sideView=renderer.domElement.toDataURL('image/jpeg',.87);
 arms.visible=true;
 renderer.render(scene6,firstCamera);
 const first=renderer.domElement.toDataURL('image/jpeg',.87);
 let close=null;
 if(name==='transfer'||name==='release'){
  arms.visible=false;
  const camera=new T.PerspectiveCamera(34,innerWidth/innerHeight,.015,30);
  const offset=new T.Vector3(-.52,.14,-.35).applyQuaternion(r.root.quaternion);
  camera.position.copy(ballMesh.position).add(offset);
  camera.lookAt(ballMesh.position);
  camera.layers.enable(1);
  renderer.render(scene6,camera);
  close=renderer.domElement.toDataURL('image/jpeg',.92);
 }
 arms.visible=show;
  const center=name==='release'?new T.Vector3(...trace.findLast(e=>e.type==='release'&&e.side===side).p):ball.p;
 const contact=name==='transfer'||name==='release'?body.handContact(center,BallPhysics.R):null;
 gates.set(name,{sideView,first,close,t:sim, state:V06.snapshot, metrics:body.metrics(),contact});
}
let walked=[];
window.poseEvidence=()=>({gates:Object.fromEntries(gates),walked});
function renderGate(){
 if(menuState!=='play')return;
 const a=actors.player.action;
 player.root.visible=partner.root.visible=ballMesh.visible=true;
 ballMesh.position.copy(ball.p);ballMesh.quaternion.fromArray(ball.q);
 if(!gates.size&&sim>=160)gate('neutral','partner');
 if(ball.owner==='player'&&ball.attachment==='glove'&&!a)gate('catch','player');
 if(ball.owner==='player'&&ball.attachment==='bare'&&a?.kind==='extract')gate('transfer','player');
 if(a?.kind==='delivery'){
   const u=(sim-a.at)/1000/(a.duration||.85);
   if(u>=.34&&!a.released)gate('plant','player');
   if(a.released&&u<.62)gate('release','player');
   if(u>=.74&&u<.92)gate('follow','player');
 }
 if(window.recordWalk&&walked.length<180){
  if(walked.length===0||sim-walked.at(-1).t>=24)walked.push({t:sim,pos:player.root.position.toArray(),metrics:humanBodies.player.metrics()});
 }
}
"""
head, tail = source.rsplit("</script>", 1)
hook = "if(ticks%4===0){updateRig('player',h*4);updateRig('partner',h*4)}"
assert head.count(hook) == 1
head = head.replace(hook, hook[:-1] + ";poseHumans();renderGate()}")
fixture = game / ".human-pose-evidence.html"
fixture.write_text(head+extension+"</script>"+tail, encoding="utf-8")
try:
    with sync_playwright() as api:
        browser = api.chromium.launch(**browser_launch())
        page = browser.new_page(viewport={"width":640,"height":480})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(args.origin.rstrip("/")+"/"+fixture.name)
        page.wait_for_function("!!window.poseEvidence")
        page.locator("#cfgBtn").press("Enter")
        page.fill("#distanceNumber","8")
        page.fill("#session-seed","15")
        for side in ("player","partner"):
            page.locator(f"#pitch-{side}-rpm").evaluate("(field) => {field.value = 1500}")
        page.select_option("#shadow-mode","off")
        page.click("#cfgBack")
        page.mouse.move(320,240)
        page.locator("#startBtn").press("Enter")
        page.wait_for_function("!!V06.snapshot.locked")
        page.evaluate("document.exitPointerLock()")
        page.wait_for_function("!V06.snapshot.locked")
        page.mouse.move(320,240)
        page.wait_for_function("V06.snapshot.owner==='player'&&V06.snapshot.attachment==='glove'",timeout=20000)
        page.wait_for_timeout(350)
        page.mouse.down()
        page.wait_for_timeout(850)
        page.mouse.up()
        page.wait_for_function("V06.snapshot.returns>=1",timeout=20000)
        page.keyboard.press("KeyV")
        page.evaluate("window.recordWalk=true")
        page.keyboard.down("KeyW")
        page.wait_for_timeout(700)
        page.screenshot(path=str(args.output/"walk.png"))
        page.keyboard.up("KeyW")
        page.wait_for_timeout(480)
        page.keyboard.down("KeyA")
        page.wait_for_timeout(580)
        page.keyboard.up("KeyA")
        page.wait_for_timeout(520)
        evidence=page.evaluate("poseEvidence()")
        assert not errors, errors
        assert set(evidence["gates"])=={"neutral","catch","transfer","plant","release","follow"}, evidence["gates"].keys()
        for name,gate in evidence["gates"].items():
            for camera in ("sideView","first","close"):
                frame=gate.pop(camera)
                if frame:
                    path=args.output/f"{name}-{camera}.jpg"
                    path.write_bytes(base64.b64decode(frame.split(",")[1]))
        evidence["sourceSha256"]=hashlib.sha256(source.encode()).hexdigest()
        (args.output/"poses.json").write_text(json.dumps(evidence,indent=2),encoding="utf-8")
        print({name:val["t"] for name,val in evidence["gates"].items()},flush=True)
        print("Locomotion samples:",len(evidence["walked"]),flush=True)
        browser.close()
finally:
    fixture.unlink()
