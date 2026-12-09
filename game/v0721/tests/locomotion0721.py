"""Paired browser input and 1x simulation-time rendering. No device FPS claim."""
import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch

ROOT=Path(__file__).resolve().parents[3]
KIT=Path(__file__).parent
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path,required=True)
p.add_argument('--capture',action='store_true')
a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
adapter=(KIT/'fixed_adapter.js').read_text()
adapter=adapter.replace("new T.Vector3(.1,1.65,3.0)","new T.Vector3(.1,1.55,3.7)").replace("new T.Vector3(3.0,1.4,-.65)","new T.Vector3(3.7,1.4,-.50)")
PROBES=r"""
window.noGaitShadows=()=>{renderer.shadowMap.enabled=false};
window.gaitProbe=()=>({
  t:sim,pitch:cameraLook,eye:arr(eye6()),root:arr(player.root.position),hips:arr(wp(player.bones.hips)),
  owner:ball.owner,attachment:ball.attachment,run:!!window.V072Run,
  wrist:arr(wp(player.bones.Rhand)),grip:arr(wp(player.grip)),ball:arr(ball.p),
  feet:Object.fromEntries(['L','R'].map(side=>{
    const st=footState.get(player)?.feet[side];
    const foot=player.bones[side+'foot'];
    return [side,{p:arr(wp(foot)),anchor:st?.anchor?arr(st.anchor):null,
      swing:!!st?.swing,phase:st?.phase??null,pitch:st?.pitch||0}];
  }))
});
window.holdFixture=()=>{
  ball.owner='player';ball.attachment='bare';ball.phase='held';ball.heldOffset=null;
  ball.caughtAt=sim;actors.player.holdFrom=null;actors.player.armTarget=null;stage='held';
};
window.handSurface=()=>{
  const mesh=player.palmMeshes[0],g=mesh.geometry;
  const attrs=g.attributes, toward=new T.Vector3(), center=wp(player.grip);
  if(mesh.skeleton)mesh.skeleton.update();
  let vertices=0,inside=0,depth=0,counts={};
  for(let i=0;i<attrs.position.count;i++){
    const name=mesh.skeleton.bones[attrs.skinIndex.getX(i)].name;
    if(!name.startsWith('Rfinger'))continue;
    mesh.getVertexPosition(i,toward).applyMatrix4(mesh.matrixWorld);
    const overlap=BallPhysics.R-center.distanceTo(toward);
    vertices++;if(overlap>1e-4){inside++;depth=Math.max(depth,overlap);counts[name]=(counts[name]||0)+1;}
  }
  return {vertices,inside,depth,counts,socketError:ball.p.distanceTo(center)};
};
"""
# Fixed adapter uses actual keyboard/mouse events; measurements never drive input.
actions={
 0:[('down','w')],34:[('up','w')],43:[('down','d')],54:[('up','d')],
 61:[('down','s')],69:[('up','s')],74:[('down','a')],82:[('up','a')],
 90:[('press','w')],92:[('down','w')],110:[('up','w')],
 122:[('down','c'),('down','w')],130:[('up','c'),('up','w')],
}
def run(browser,version):
    source=(ROOT/f'game/캐치볼-{version}.html').read_text()
    edited=source.replace('tick(real){const now=clock(real);','tick(real){if(window.__fixed)return;const now=clock(real);')
    assert edited!=source
    head,tail=edited.rsplit('</script>',1)
    pg=browser.new_page(viewport={'width':320,'height':240})
    pg.set_default_timeout(60000)
    errors=[]
    pg.on('pageerror',lambda msg:errors.append(str(msg)))
    pg.set_content(head+adapter+PROBES+'</script>'+tail)
    pg.wait_for_function('!!window.V06')
    pg.evaluate('__fixedStart()')
    pg.mouse.move(160,120)
    pg.locator('#startBtn').press('Enter')
    pg.locator('#menu').wait_for(state='hidden')
    pg.evaluate('document.exitPointerLock()')
    pg.evaluate('noGaitShadows()')
    rows=[]; images=[]
    def image(data):
        return Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
    def frame(i,tag,angle):
        if a.capture:
            sample=pg.evaluate('view=>__advance(66,view)',angle)
            images.append(image(sample['png']))
        else:
            pg.evaluate('()=>{for(let i=0;i<33;i++)step(.002)}')
        row=pg.evaluate('gaitProbe()');row['tag']=tag;rows.append(row)
    # Show the same input sequence in three continuous passes, one angle per pass.
    for i in range(145):
        for action,key in actions.get(i,[]):
            getattr(pg.keyboard,action)(key)
        angle='side' if i<41 else 'rear' if i<119 else 'first'
        frame(i,'movement',angle)
    pg.evaluate('holdFixture()')
    for i in range(45):
        if i==18:pg.keyboard.down('ArrowDown')
        if i==27:pg.keyboard.up('ArrowDown')
        if i==30:pg.keyboard.down('ArrowUp')
        if i==39:pg.keyboard.up('ArrowUp');pg.mouse.down()
        if i==43:pg.mouse.up()
        frame(i,'controlled bare-hand fixture', 'first')
        if i in (15,29): rows[-1]['surface']=pg.evaluate('handSurface()')
    pg.close()
    assert not errors, errors
    return {'version':version,'html_sha256':hashlib.sha256(source.encode()).hexdigest(),'frames':rows},images

with sync_playwright() as playwright:
    browser=playwright.chromium.launch(**browser_launch())
    baseline,left=run(browser,'0.7.2')
    print('baseline captured',flush=True)
    improved,right=run(browser,'0.7.2.1')
    print('candidate captured',flush=True)
    browser.close()

def metrics(record):
    frames=record['frames'][:145]
    horizontal=lambda a,b:math.hypot(a[0]-b[0],a[2]-b[2])
    results={}
    for name,lo,hi in [('forward',4,33),('lateral',43,83),('run',94,110),('stop',110,120)]:
        subset=frames[lo:hi]
        lots=[0,0];starts=[];last={}
        for j,(u,v) in enumerate(zip(subset,subset[1:])):
            for i,side in enumerate(('L','R')):
                x,y=u['feet'][side],v['feet'][side]
                if not x['swing'] and not y['swing']:
                    lots[i]+=horizontal(x['p'],y['p'])
                if x['swing'] and not y['swing']:
                    if side in last:starts.append(horizontal(last[side],y['p']))
                    last[side]=y['p']
        results[name]=dict(ankle_travel_during_stance_m=lots,
          same_foot_stride_m=starts, root_distance_m=horizontal(subset[0]['root'],subset[-1]['root']),
          hips_vertical_range_m=max(x['hips'][1] for x in subset)-min(x['hips'][1] for x in subset),
          eye_vertical_range_m=max(x['eye'][1] for x in subset)-min(x['eye'][1] for x in subset),
          run_frames=sum(x['run'] for x in subset),
          flight_frames=sum(all(f['swing'] for f in x['feet'].values()) for x in subset))
    results['hand']=[f['surface'] for f in record['frames'] if 'surface' in f]
    return results
baseline['metrics']=metrics(baseline)
improved['metrics']=metrics(improved)
(a.out/'comparison.json').write_text(json.dumps([baseline,improved],indent=2))
if a.capture:
    frames=a.out/'frames';frames.mkdir(exist_ok=True)
    for i,(x,y) in enumerate(zip(left,right)):
        panel=Image.new('RGB',(x.width*2,x.height+22))
        panel.paste(x,(0,22));panel.paste(y,(x.width,22))
        draw=ImageDraw.Draw(panel)
        left_tag='0.7.2 reference';right_tag='0.7.2.1 candidate'
        if i>=145:left_tag+=' | bare hold fixture';right_tag+=' | bare hold fixture'
        draw.text((8,5),left_tag,fill='white');draw.text((x.width+8,5),right_tag,fill='white')
        panel.save(frames/f'{i:04}.jpg',quality=88)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','500/33',
                    '-i',str(frames/'%04d.jpg'),'-c:v','libx264','-pix_fmt','yuv420p',
                    str(a.out/'0.7.2-vs-0.7.2.1.mp4')],check=True)
print(json.dumps({r['version']:r['metrics'] for r in (baseline,improved)},indent=2))
