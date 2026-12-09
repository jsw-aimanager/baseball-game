"""Render all Walk_Loop channels on the existing CC0 experimental character."""
import base64
import io
import json
from pathlib import Path
import struct
import subprocess
import sys
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch

root = Path(__file__).resolve().parents[3]
out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
assets = root/'game/v071/assets'

def glb(name):
    data = (assets/name).read_bytes()
    length, = struct.unpack_from('<I',data,12)
    return json.loads(data[20:20+length]), data[28+length:]

source, binary = glb('walk-source.glb')
target, _ = glb('candidate-character.glb')
clip = next(a for a in source['animations'] if a['name']=='Walk_Loop')

def floats(access):
    a = source['accessors'][access]
    view = source['bufferViews'][a['bufferView']]
    count = {'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]*a['count']
    assert a['componentType']==5126 and not view.get('byteStride')
    return struct.unpack_from(f'<{count}f', binary, view.get('byteOffset',0)+a.get('byteOffset',0))

tracks = []
for channel in clip['channels']:
    node = source['nodes'][channel['target']['node']]
    path = channel['target']['path']
    sampler = clip['samplers'][channel['sampler']]
    assert sampler.get('interpolation','LINEAR')=='LINEAR'
    assert 'matrix' not in node
    tracks.append([node['name'],path,node.get(path),floats(sampler['input']),floats(sampler['output'])])

script = """
const walkData=__WALK__;
const walkNodes=__NODES__;
const walkMirror=new T.Matrix4().makeScale(1,1,-1);
const walkRoot=new T.Group(),walkMap=new Map();
for(const n of walkNodes){
 const b=new T.Object3D(); b.name=n.name;
 if(n.translation)b.position.fromArray(n.translation);
 if(n.rotation)b.quaternion.fromArray(n.rotation);
 if(n.scale)b.scale.fromArray(n.scale);
 walkMap.set(n.name,b);
}
const childNodes=new Set();
for(const n of walkNodes)for(const index of n.children||[]){
 childNodes.add(index);walkMap.get(n.name).add(walkMap.get(walkNodes[index].name));
}
walkNodes.forEach((n,i)=>{if(!childNodes.has(i))walkRoot.add(walkMap.get(n.name));});
const tracks=walkData.filter(([name])=>walkMap.has(name)).map(([name,path,from,times,values])=>{
 const b=walkMap.get(name),rotation=path==='rotation';
 const start=rotation?new T.Quaternion().fromArray(from||[0,0,0,1]).invert():new T.Vector3().fromArray(from||(path==='scale'?[1,1,1]:[0,0,0]));
 const rest=(rotation?b.quaternion:path==='scale'?b.scale:b.position).clone();
 return {b,path,rotation,start,rest,times,values};
});
const walkDuration=Math.max(...tracks.map(x=>x.times.at(-1)));
window.walkRender=(seconds,angle,full)=>{
 renderer.shadowMap.enabled=false;
 player.root.visible=arms.visible=ballMesh.visible=false;
 partner.root.visible=true;partner.glove.visible=false;
 partnerSkin.setEnabled(true);
 partner.bones.head.traverse(o=>{if(o.isMesh)o.visible=false});
 // The controller comparison uses the same root path, facing, body and camera.
 const dt=.02;
 if(window.walkPrev===undefined)window.walkPrev=seconds;
 const advance=seconds-window.walkPrev;
 if(advance>0){sim+=advance*1000;partner.root.position.z+=2.4*advance;}
 window.walkPrev=seconds;
 aiYaw=Math.PI;
 updateRig('partner',advance>0?advance:dt);
 partnerSkin.update();partnerSkin.hands.visible=false;
 const r=new T.Vector3(),q=new T.Quaternion(),s=new T.Vector3(),origin=partner.root.position;
 if(full){
  const t=seconds%walkDuration;
  for(const {b,path,rotation,start,rest,times,values} of tracks){
   let i=0;while(i<times.length-2&&times[i+1]<t)i++;
   const u=T.MathUtils.clamp((t-times[i])/Math.max(.00001,times[i+1]-times[i]),0,1);
   if(rotation){const sample=new T.Quaternion().fromArray(values,i*4).slerp(new T.Quaternion().fromArray(values,(i+1)*4),u);b.quaternion.copy(rest).multiply(start).multiply(sample);}
   else{const sample=new T.Vector3().fromArray(values,i*3).lerp(new T.Vector3().fromArray(values,(i+1)*3),u);
    if(path==='scale')b.scale.copy(rest).multiply(sample.divide(start));else b.position.copy(rest).add(sample.sub(start));}
  }
  walkRoot.updateMatrixWorld(true);
  for(let i=0;i<partnerSkin.names.length;i++){
   const name=partnerSkin.names[i],b=walkMap.get(name),bone=partnerSkin.bones[i];if(!b)continue;
   const world=b.matrixWorld.clone().premultiply(walkMirror).multiply(walkMirror);
   world.decompose(r,q,s);
   bone.position.copy(r.multiplyScalar(.96).applyAxisAngle(new T.Vector3(0,1,0),aiYaw).add(origin));
   bone.quaternion.setFromAxisAngle(new T.Vector3(0,1,0),aiYaw).multiply(q);bone.scale.copy(s).multiplyScalar(.96);
  }
  partnerSkin.group.updateMatrixWorld(true);
 }
 const c=__fixedCamera;c.fov=42;c.updateProjectionMatrix();c.layers.enable(1);
 c.position.copy(origin).add(angle==='rear'?new T.Vector3(.2,1.5,-3.8):new T.Vector3(3.8,1.45,-.3));c.lookAt(origin.clone().add(new T.Vector3(0,.95,0)));
 renderer.render(scene6,c);
 return {png:renderer.domElement.toDataURL('image/jpeg',.9),tracks:tracks.length,duration:walkDuration,
  draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,
  handGap:full?wp(partnerSkin.bones[partnerSkin.names.indexOf('hand_l')]).distanceTo(wp(partner.bones.Lhand)):null};
};
""".replace('__WALK__',json.dumps(tracks,separators=(',',':'))).replace('__NODES__',json.dumps(target['nodes'],separators=(',',':')))
source_html = (root/'game/캐치볼-0.7.2.1.html').read_text()
source_html = source_html.replace('tick(real){const now=clock(real);','tick(real){if(window.__fixed)return;const now=clock(real);')
head,tail = source_html.rsplit('</script>',1)
adapter=(Path(__file__).parent/'fixed_adapter.js').read_text()
series=[]
with sync_playwright() as playwright:
    browser=playwright.chromium.launch(**browser_launch())
    pg=browser.new_page(viewport={'width':384,'height':288})
    errors=[]
    pg.on('pageerror',lambda error: errors.append(str(error)))
    pg.set_content(head+adapter+script+'</script>'+tail)
    pg.wait_for_function('!!window.walkRender')
    pg.locator('#startBtn').press('Enter')
    pg.locator("#menu").wait_for(state="hidden")
    pg.evaluate('__fixedStart()')
    for i in range(90):
        angle='side' if i<45 else 'rear'
        captured=[pg.evaluate('args=>walkRender(...args)',[i/30,angle,full]) for full in (False,True)]
        images=[Image.open(io.BytesIO(base64.b64decode(r.pop('png').split(',')[1]))).convert('RGB') for r in captured]
        w,h=images[0].size
        frame=Image.new('RGB',(w*2,h+25));frame.paste(images[0],(0,25));frame.paste(images[1],(w,25))
        d=ImageDraw.Draw(frame)
        d.text((6,5),'Same body | gameplay follower',fill='white')
        d.text((w+6,5),'Same body | full CC0 Walk_Loop',fill='white')
        frame.save(out/f'{i:04d}.jpg',quality=90)
        series.append(captured)
    assert not errors,errors
    browser.close()
(out/'full-walk.json').write_text(json.dumps(series))
subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','30','-i',str(out/'%04d.jpg'),'-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p',str(out.parent/'캐치볼-전체-Walk-리타게팅-시험.mp4')],check=True)
