"""Replay one seeded throw per scene, comparing the same public HTML and candidate."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

game = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(game/'v0721/tests'))
from browser_setup import browser_launch

parser = argparse.ArgumentParser()
parser.add_argument('origin',help='Local HTTP server serving game/')
parser.add_argument('out', type=Path)
parser.add_argument('--measure-only', action='store_true')
parser.add_argument("--before", required=True, type=Path, help="Previous MPFB2 standalone candidate")
args = parser.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
capture_dir=args.out/'frames'
capture_dir.mkdir(exist_ok=True)

extension = """
let chainCamera;
window.chainTrial=(side,power)=>{
 document.getElementById('pitch-player-rpm').value='1500';
 document.getElementById('pitch-partner-rpm').value='1500';
 V06.start();window.__chainFixed=true;clock=()=>sim;last=sim;accumulator=0;
 renderer.shadowMap.enabled=false;
 for(let i=0;i<125;i++)step(.002);
 chainCamera=new T.PerspectiveCamera(43,512/384,.02,100);
 readyAt=Infinity;ball.owner=side;ball.attachment='bare';ball.phase='held';ball.heldOffset=null;
 actors[side].armTarget=null;actors[side].holdFrom=null;
};
window.chainPrepare=(side,power)=>{readyAt=Infinity;prepareThrow(side,power)};
const surfaceTests=new WeakMap();
function measureHand(human,center,radius){
 const mesh=human.body,geo=mesh.geometry;
 let ids=surfaceTests.get(mesh);
 if(!ids){
  ids=[];
  for(let i=0;i<geo.index.count;i+=3){
   const tri=[0,1,2].map(k=>geo.index.getX(i+k));
   if(tri.some(v=>mesh.skeleton.bones[geo.attributes.skinIndex.getX(v)].name.startsWith('RightHand')))ids.push(tri);
  }
  surfaceTests.set(mesh,ids);
 }
 const cached=new Map(),tri=new T.Triangle(),point=new T.Vector3();
 let minimum=Infinity,penetrating=0;
 for(const id of ids){
  const vertices=id.map(i=>{
   if(!cached.has(i)){
    const v=new T.Vector3().fromBufferAttribute(geo.attributes.position,i);
    cached.set(i,mesh.localToWorld(mesh.applyBoneTransform(i,v)));
   }
   return cached.get(i);
  });
  tri.set(...vertices).closestPointToPoint(center,point);
  const gap=point.distanceTo(center);
  minimum=Math.min(minimum,gap);
  if(gap<radius-.001)penetrating++;
 }
 return {minimum,depth:Math.max(0,radius-minimum),penetrating};
}
window.chainProbe=side=>{
 const a=actors[side],r=a.rig,f=footState.get(r)?.feet.L;
 const position=name=>arr(wp(r.bones[name]));
 const rotation=name=>r.bones[name].getWorldQuaternion(new T.Quaternion()).toArray();
 const human=V06.humanBodies?.[side];
 const release=sim===ball.releasedAt&&ball.lastThrower===side?trace.findLast(e=>e.type==='release'&&e.side===side):null;
 const center=release?new T.Vector3(...release.p):ball.owner===side&&ball.attachment==='bare'?ball.p:null;
 const meshContact=center&&human?measureHand(human,center,BallPhysics.R):null;

 return {
  t:sim, human:human?.metrics(), meshContact, phase:a.action?.kind,token:a.action?.token,at:a.action?.at,duration:a.action?.duration,
  aimLocked:a.action?.aimLocked, released:a.action?.released,
  p:Object.fromEntries(['hips','chest','Rupper_arm','Rforearm','Rhand','Lfoot','Rfoot'].map(n=>[n,position(n)])),
  q:Object.fromEntries(['hips','chest','Rupper_arm','Rforearm','Rhand'].map(n=>[n,rotation(n)])),
  root:arr(r.root.position),grip:arr(wp(r.grip)),pocket:arr(wp(r.pocket)),ball:arr(ball.p),owner:ball.owner,
  footSwing:!!f?.swing,footAnchor:f&&arr(f.p)
 };
};
window.chainAdvance=(side,ms)=>{
 const q=[];
 for(let i=0;i<ms/2;i++){step(.002);if(ticks%4===0){V06.poseHumans?.();q.push(chainProbe(side))}}
 return q;
};
window.chainImage=(side,first)=>{
 const r=actors[side].rig,c=chainCamera;
 player.root.visible=partner.root.visible=ballMesh.visible=true;
 ballMesh.position.copy(ball.p);ballMesh.quaternion.fromArray(ball.q);
 arms.visible=first;
 c.fov=first?Number(fov.value):43;c.updateProjectionMatrix();c.layers.set(0);
 if(first){
  c.position.copy(eye6());
  c.rotation.order='YXZ';c.rotation.set(-.89*cameraLook,-cameraYaw,0);
 }else{
  c.layers.enable(1);
  const relative=(x,y,z)=>new T.Vector3(x,y,z).applyQuaternion(r.root.quaternion).add(r.root.position);
  c.position.copy(relative(-3.0,1.46,-1.10));
  c.lookAt(relative(0,.96,-.04));
 }
 V06.poseHumans?.();V06.partnerSkin?.update();renderer.render(scene6,c);
 return renderer.domElement.toDataURL('image/jpeg',.88);
};
"""

def capture(page,side,first):
    import base64
    payload=page.evaluate('([side,fp])=>chainImage(side,fp)',[side,first])
    return Image.open(io.BytesIO(base64.b64decode(payload.split(',')[1]))).convert('RGB')

def simulate(browser,source,side,power,video):
    page = browser.new_page(viewport={'width':384,'height':288})
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    original='tick(real){const now=clock(real);'
    modified=source.replace(original,'tick(real){if(window.__chainFixed)return;const now=clock(real);')
    assert modified!=source
    head,tail=modified.rsplit('</script>',1)
    fixture=head+extension+'</script>'+tail
    temporary=game/f'.contact-compare-{args.out.name}-{side}.html'
    temporary.write_text(fixture, encoding='utf-8')
    try:
        page.goto(args.origin.rstrip('/')+'/'+temporary.name)
    finally:
        temporary.unlink()

    page.wait_for_function('!!window.chainTrial')
    page.locator('#cfgBtn').press('Enter')
    page.fill('#distanceNumber','8')
    page.fill('#session-seed','15')
    page.locator('#cfgBack').press('Enter')
    page.evaluate('([side,power])=>chainTrial(side,power)',[side,power])
    page.wait_for_timeout(220)
    page.evaluate('([side,power])=>chainPrepare(side,power)',[side,power])
    try:
        page.wait_for_function("side=>V06.snapshot.actions[side]==='extract'",arg=side,timeout=10000)
    except Exception:
        print(side,power,errors,page.evaluate("({state:V06.snapshot.actions,trace:V06.trace.slice(-7)})"),flush=True)
        raise
    series,images=[],[]
    for i in range(25):
        series.extend(page.evaluate('([side,ms])=>chainAdvance(side,ms)',[side,50]))
        if video:
            images.append((capture(page,side,False),capture(page,side,True)))
    trace=page.evaluate('V06.trace.filter(x=>x.type!=="near-hand")')
    page.close()
    assert not errors,errors
    active=[x for x in series if x['phase']=='delivery']
    release=next(x for x in trace if x['type']=='release' and x['side']==side)
    drive=[r for r in active if r['t']<=release['t']]
    landing=next((b['t'] for a,b in zip(active,active[1:]) if a['footSwing'] and not b['footSwing']),None)
    release_frame=min(active,key=lambda row:abs(row['t']-release['t']))
    def speeds(key,source,window):
        if source=='q' or key.endswith('Q') or key in ('wristLocal','wristWorld'):
            def measure(a,b):
                return math.degrees(2*math.acos(min(1,abs(sum(v*w for v,w in zip(a,b))))))
        else:
            measure=math.dist
        def peak(rows):
            return max(((measure(source_values(a),source_values(b))/((b['t']-a['t'])/1000),b['t']-release['t'])
                for a,b in zip(rows,rows[1:])),default=(0,0))
        def source_values(row):
            return row[source][key] if source else row[key]
        return peak(window)
    support=[r for r in drive if r['t']>=(landing or (drive[-1]['t']-160)) and not r['footSwing']]
    drift=max((math.dist(r['p']['Lfoot'],support[0]['p']['Lfoot']) for r in support),default=None)
    min_glove=min(math.dist(r['grip'],r['pocket']) for r in drive if r['owner']==side)
    summary={'power':power,'side':side,'release':release,'front_landing_ms_from_release':landing-release['t'] if landing else None,
      'front_drift_m_to_release':drift,'hip_peak_deg_s_ms':speeds('hips','q',drive),
      'torso_peak_deg_s_ms':speeds('chest','q',drive),'upper_arm_peak_deg_s_ms':speeds('Rupper_arm','q',drive),
      'hand_peak_m_s_ms':speeds('grip','',drive),'max_wrist_deg_per_8ms':speeds('Rhand','q',active)[0]*.008,
      'grip_error_m':math.dist(release_frame['grip'],release['p']),'min_glove_pocket_to_grip_m':min_glove,
      'hip_displacement_m':math.dist(drive[0]['p']['hips'],release_frame['p']['hips'])}
    if release_frame.get('human'):
        near = release_frame['human']
        start = next(row for row in drive if (row['t']-row['at'])/1000/row['duration']>=.34)
        planted=[row['human']['feet']['Left'] for row in drive if row['t'] >= start['t']]
        summary['visible_mesh'] = {
            'lead_heel_drift_m':max(math.dist(f['heel'],planted[0]['heel']) for f in planted),
            'lead_min_height_m':min(f['lowest'] for f in planted),
            'grip_center_nearest_vertex_m':near['handSurfaceM'],
            'vertices_inside_33_5mm_at_release':near['insideBallVertices'],
            'hips_peak_deg_s_ms':speeds('hipQ','human',drive),
            'chest_peak_deg_s_ms':speeds('chestQ','human',drive),
            'arm_peak_deg_s_ms':speeds('armQ','human',drive),
            'wrist_local_peak_deg_per_8ms':speeds('wristLocal','human',active)[0]*.008,
            'wrist_peak_ms_from_release':speeds('wristLocal','human',active)[1],
            'release_mesh_contact':release_frame.get('meshContact'),
            'wrist_world_peak_deg_per_8ms':speeds('wristWorld','human',active)[0]*.008 if 'wristWorld' in near else None,

        }
    return dict(summary=summary,samples=series,trace=trace),images

builds=[args.before, game/'캐치볼-0.7.3.1.html']
scenes=[('player',.43,'Light throw'),('player',.9,'Firm throw'),('partner',.82,'Partner return')]
sources=[file.read_text(encoding='utf-8') for file in builds]
out={'hashes':[hashlib.sha256(t.encode()).hexdigest() for t in sources],'scenes':{}}
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_launch())
    index=0
    for side,power,title in scenes:
        paired=[simulate(browser,src,side,power,not args.measure_only) for src in sources]
        out['scenes'][title]=[item[0] for item in paired]
        print(title,[x[0]['summary'] for x in paired],flush=True)
        for before,after in zip(paired[0][1],paired[1][1]):
            w,h=before[0].size
            sheet=Image.new('RGB',(w*2,2*(h+24)),(19,24,28))
            draw=ImageDraw.Draw(sheet)
            for i,(cell,version) in enumerate(zip((before,after),('Previous MPFB2','Contact revision'))):
                for j,angle in enumerate(('side','first person')):
                    y=j*(h+24)
                    sheet.paste(cell[j],(i*w,y+24))
                    draw.text((i*w+9,y+6),f'{title} | {version} | {angle}',fill='white')
            sheet.save(capture_dir/f'{index:04}.jpg',quality=90)
            index+=1
        (args.out/'measurements.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    browser.close()
if not args.measure_only:
    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','20','-i',str(capture_dir/'%04d.jpg'),
        '-c:v','libx264','-threads','2','-pix_fmt','yuv420p',str(args.out/'0.7.3.1-contact-comparison.mp4')],check=True)
