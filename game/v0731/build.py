"""Build a standalone candidate alongside the byte-identical public release."""
import base64
from pathlib import Path
import re

here = Path(__file__).resolve().parent
game = here.parent
source = (game / "캐치볼-0.7.3.html").read_text(encoding="utf-8")

def uri(code):
    return "data:text/javascript;base64," + base64.b64encode(code.encode()).decode()

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise ValueError(f"Expected one public integration point: {old[:75]}")
    source = source.replace(old, new, 1)

three = re.findall(r"import \* as T from '([^']+)'", source)[-1]
asset = uri("export const asset = " + (here / "mpfb-player.json").read_text() + ";")
driver = (here / "human.js").read_text()
driver = driver.replace("../v05-release/vendor/three.module.js", three).replace("./asset.js", asset)
old = re.search(r"import \{attachPartnerSkin\} from '[^']+';", source)[0]
replace(old, "import {makeHuman} from '" + uri(driver) + "';")
old = re.search(r"const arms=player\.firstPerson\(\);const partnerSkin=.*?sun\.shadow\.camera\.layers\.enable\(1\);", source)[0]
replace(old, """for(const rig of [player,partner]){
 rig.root.traverse(o=>{
  if(!o.isMesh)return;
  let node=o;
  while(node&&node!==rig.glove)node=node.parent;
  if(!node)o.visible=false;
 });
}
""" + (here / "integration.js").read_text() + "sun.shadow.camera.layers.enable(1);")
old = re.search(r"const skinLabel=document\.createElement\('label'\);const skinSelect=.*", source)
if old is None:
    old = re.search(r"const skinLabel=document\.createElement\('label'\);skinLabel\.textContent='상대 인체 표시 '.*?cfg\.append\(skinLabel\);", source)
replace(old[0], "")
replace("window.V06={partnerSkin,start,", "window.V06={humanBodies,poseHumans,start,")
replace("partnerSkin.update();renderer.render(scene6,camera)", "poseHumans();renderer.render(scene6,camera)")
replace("<title>캐치볼 0.7.3</title>", "<title>캐치볼 0.7.3.1</title>")
replace("<h1>캐치볼 0.7.3</h1>", "<h1>캐치볼 0.7.3.1</h1>")
replace("<small>CATCHBALL / 0.7.3</small>", "<small>CATCHBALL / 0.7.3.1</small>")
(game / "캐치볼-0.7.3.1.html").write_text(source, encoding="utf-8")
