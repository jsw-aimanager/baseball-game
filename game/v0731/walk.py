"""Same W/A/stop sequence and game renderer, with fixed simulation time."""
import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
game = here.parent
sys.path.insert(0, str(game / "v0721/tests"))
from browser_setup import browser_launch

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("origin")
parser.add_argument("output", type=Path)
parser.add_argument("--before", required=True, type=Path, help="Previous MPFB2 standalone candidate")
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
extension = """
window.walkStart=()=>{
 V06.start();window.__walkFixed=true;clock=()=>sim;last=sim;accumulator=0;
 renderer.shadowMap.enabled=false;readyAt=Infinity;
 for(let i=0;i<120;i++){step(.002);if(ticks%4===0)poseHumans();}
};
window.walkFrame=(frames)=>{
 const samples=[];
 for(let i=0;i<frames;i++){
  step(.002);if(ticks%4!==0)continue;
  poseHumans();samples.push({t:sim,root:arr(player.root.position),metrics:humanBodies.player.metrics()});
 }
 const camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.02,100);
 const relative=(x,y,z)=>new T.Vector3(x,y,z).applyQuaternion(player.root.quaternion).add(player.root.position);
 camera.position.copy(relative(-2.9,1.25,1.24));camera.lookAt(relative(0,.87,-.09));camera.layers.enable(1);
 player.root.visible=true;partner.root.visible=true;arms.visible=false;
 renderer.render(scene6,camera);
 return {samples,frame:renderer.domElement.toDataURL('image/jpeg',.86)};
};
"""
def sweep(browser, path, tag):
    source = path.read_text()
    changed=source.replace("tick(real){const now=clock(real);","tick(real){if(window.__walkFixed)return;const now=clock(real);")
    assert changed!=source
    head,tail=changed.rsplit("</script>",1)
    fixture=game/f".contact-walk-{tag}.html"
    fixture.write_text(head+extension+"</script>"+tail)
    try:
        page=browser.new_page(viewport={"width":420,"height":320})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(args.origin.rstrip("/")+"/"+fixture.name)
        page.wait_for_function("!!window.walkStart")
        page.evaluate("walkStart()")
        samples,images=[],[]
        for code,count,label in [("KeyW",24,"Forward"),(None,12,"Stop"),("KeyA",14,"Side step"),(None,12,"Stop")]:
            if code:
                page.keyboard.down(code)
            for _ in range(count):
                result=page.evaluate("walkFrame(25)")
                samples.extend(result["samples"])
                image=Image.open(io.BytesIO(base64.b64decode(result["frame"].split(",")[1]))).convert("RGB")
                images.append((label,image))
            if code:
                page.keyboard.up(code)
        assert not errors,errors
        page.close()
    finally:
        fixture.unlink()
    distance=max(math.dist(row["root"],samples[0]["root"]) for row in samples)
    assert distance>.9,distance
    return samples,images,hashlib.sha256(source.encode()).hexdigest()

def summarize(rows):
    summary={}
    for explicit in (False, True):
        if explicit and "stage" not in rows[0]["metrics"]["feet"]["Left"]:continue
        runs=[]
        for side in ("Left","Right"):
            last=None
            for row in rows:
                foot=row["metrics"]["feet"][side]
                target=foot["anchor"]
                if abs(target[1])>.002 or explicit and foot["stage"]!="support":
                    last=None
                    continue
                if last is None or math.dist(target,last["target"])>.002:
                    last={"target":target,"from":row["t"],"heel":foot["heel"],"peak":0}
                    runs.append(last)
                last["duration"]=row["t"]-last["from"]
                last["peak"]=max(last["peak"],math.dist(foot["heel"],last["heel"]))
        kept=[run for run in runs if run["duration"]>=100]
        summary["support" if explicit else "same_filter"]={
            "count":len(kept),"peak_heel_m":max(run["peak"] for run in kept),
            "contacts":kept}
    return summary

with sync_playwright() as api:
    browser=api.chromium.launch(**browser_launch())
    before=sweep(browser,args.before,"before")
    after=sweep(browser,game/"캐치볼-0.7.3.1.html","after")
    browser.close()

assert [row["root"] for row in before[0]]==[row["root"] for row in after[0]], "Root motion changed"
frames=args.output/"frames"
frames.mkdir(exist_ok=True)
for i,((label,l),(_,r)) in enumerate(zip(before[1],after[1])):
    w,h=l.size
    canvas=Image.new("RGB",(w*2,h+24),(20,24,25))
    draw=ImageDraw.Draw(canvas)
    for x,title,frame in [(0,"Previous MPFB2",l),(w,"Contact revision",r)]:
        canvas.paste(frame,(x,24))
        draw.text((x+8,6),f"{label} | {title}",fill="white")
    canvas.save(frames/f"{i:04}.jpg",quality=90)
data={which:{"sha256":run[2],"summary":summarize(run[0]),"samples":run[0]} for which,run in (("before",before),("after",after))}
(args.output/"walk.json").write_text(json.dumps(data,indent=2))
for which,record in data.items():
    print(which,{mode:[v["count"],v["peak_heel_m"]] for mode,v in record["summary"].items()},flush=True)
subprocess.run(["ffmpeg","-loglevel","error","-y","-framerate","20","-i",str(frames/"%04d.jpg"),"-pix_fmt","yuv420p",str(args.output/"walk-comparison.mp4")],check=True)
