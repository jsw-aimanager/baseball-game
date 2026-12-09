"""Paired 1x playback of player input and controlled fielding setups."""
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
from pose_checks import check_pose

root = Path(__file__).resolve().parents[3]
parser = argparse.ArgumentParser()
parser.add_argument('prior', type=Path)
parser.add_argument('out', type=Path)
parser.add_argument('--candidate', type=Path, default=root / 'game/캐치볼-0.7.2.1.html')
parser.add_argument('--no-video', action='store_true')
parser.add_argument('--probe-only', action='store_true')
parser.add_argument('--match', default='')
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
adapter = (Path(__file__).parent / 'fixed_adapter.js').read_text()
extension = """
window.motionSteps=ms=>{if(menuState!=='play')return;cameraLook+=(cameraLookTarget-cameraLook)*(1-Math.exp(-ms/1000/.085));for(let i=0;i<ms/2;i++)step(.002)};
window.disableMotionShadows=()=>{renderer.shadowMap.enabled=false};
window.setupMotionTrial=(kind, side)=>{
 const rig=actors[side].rig, direction=new T.Vector3(0,0,-1).applyQuaternion(rig.root.quaternion);
 readyAt=Infinity;ball.owner=null;ball.attachment=null;ball.heldOffset=null;
 actors[side].action=null;ball.phase=kind==='bounce'?'flight':kind==='rolling'?'rolling':'rest';
 ball.params=settings('player');ball.lastThrower=null;
 const moving=kind!=='rest';
 ball.p.copy(rig.root.position).addScaledVector(direction,kind==='bounce'?1.12:moving?.88:.65);
 ball.p.y=kind==='bounce'?.35:BallPhysics.R;
 ball.prev.copy(ball.p);ball.v.copy(direction).multiplyScalar(moving?-.60:0);
 if(kind==='bounce')ball.v.y=-1.6;
 ball.w=[0,0,0];aiVel.set(0,0,0);
};
window.motionTrialSettings=()=>{
 for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500';
};
window.startMotionDelivery=()=>prepareThrow("player",.65);
window.holdMotionTrial=()=>{
 ball.owner='player';ball.phase='held';ball.attachment='bare';ball.heldOffset=null;
 actors.player.action=null;actors.player.holdFrom=null;actors.player.armTarget=null;
 readyAt=Infinity;stage='held';
};
window.handOverlapProbe=()=>{
 if(ball.owner!=='player'||ball.attachment!=='bare')return null;
 const mesh=player.mesh,g=mesh.geometry,pos=g.attributes.position,s=g.attributes.skinIndex;
 const vertex=new T.Vector3(),center=wp(player.grip);mesh.skeleton.update();
 let tested=0,inside=0,depth=0;
 for(let i=0;i<pos.count;i++){
  if(!mesh.skeleton.bones[s.getX(i)].name.startsWith('Rfinger'))continue;
  mesh.getVertexPosition(i,vertex).applyMatrix4(mesh.matrixWorld);
  const overlap=BallPhysics.R-center.distanceTo(vertex);tested++;
  if(overlap>.0001){inside++;depth=Math.max(depth,overlap);}
 }
 return {tested,inside,depth_m:depth,socket_error_m:center.distanceTo(ball.p)};
};
window.motionTrialProbe=side=>{
 const r=actors[side].rig, f=footState.get(r)?.feet||{}, a=actors[side].action;
 return {sim,owner:ball.owner,attachment:ball.attachment,stage:ball.phase,
  p:arr(ball.p),eye:arr(eye6()),grip:arr(wp(r.grip)),pocket:arr(wp(r.pocket)),
  root:arr(r.root.position),hip:arr(wp(r.bones.hips)),chest:arr(wp(r.bones.chest)),
  knee:arr(wp(r.bones.Lshin)),otherKnee:arr(wp(r.bones.Rshin)),
  hipsQ:r.bones.hips.quaternion.toArray(),chestQ:r.bones.chest.quaternion.toArray(),
  feet:Object.fromEntries(Object.entries(f).map(([k,v])=>[k,{p:arr(v.p),swing:v.swing,anchor:v.anchor&&arr(v.anchor)}])),
  gloves:[player,partner].map(x=>[x.glove.parent.name,x.glove.children.filter(o=>o.isMesh).length]),
  joints:Object.fromEntries(['Lupper_arm','Lforearm','Lhand','Rupper_arm','Rforearm','Rhand'].map(k=>[k,{local:r.bones[k].quaternion.toArray(),world:r.bones[k].getWorldQuaternion(new T.Quaternion()).toArray()}])),
  phase:a?.kind||null,release:a?.released||false,pitch:cameraLook,run:!!window.V072Run};
};
"""
candidate = args.candidate
specs = [
    ('first-person hands + look down', 56, 'first', 'hold', 'player'),
    ('forward walk (side)', 40, 'side', 'walk', 'player'),
    ('side step (rear)', 40, 'rear', 'side', 'player'),
    ('W double tap, run and settle (rear)', 48, 'rear', 'run', 'player'),
    ('partner glove, original body (8m / close)', 20, 'first', 'glove', 'partner'),
    ('partner glove, candidate body (close)', 12, 'partner', 'skin', 'partner'),
    ('player: rolling ball + E', 58, 'side', 'rolling', 'player'),
    ('player: resting ball + Q', 54, 'side', 'rest', 'player'),
    ('partner: one bounce', 62, 'partner-original', 'bounce', 'partner'),
    ('partner: resting ball', 53, 'partner-original', 'rest', 'partner'),
    ('controlled standing throw, medium and follow-through', 64, 'side', 'throw', 'player'),
    ('linked inputs: run, stop, sides, view, low, pause, recover', 102, 'first', 'chain', 'player'),
]
step_ms = 50

def shot(browser, src, spec):
    title, frames, default_view, scene, side = spec
    pg = browser.new_page(viewport={'width': 384, 'height': 288})
    errors = []
    pg.on('pageerror', lambda err: errors.append(str(err)))
    modified = src.replace('tick(real){const now=clock(real);', 'tick(real){if(window.__fixed)return;const now=clock(real);')
    head, tail = modified.rsplit('</script>', 1)
    pg.set_content(head + adapter + extension + '</script>' + tail)
    pg.wait_for_function('!!window.V06')
    pg.locator('#cfgBtn').press('Enter')
    pg.fill('#distanceNumber', '8')
    pg.fill('#session-seed', '15')
    pg.locator('#cfgBack').press('Enter')
    # A controlled scene starts and freezes on the same browser task.
    pg.evaluate('()=>{motionTrialSettings();V06.start();__fixedStart();disableMotionShadows()}')
    pg.locator('#menu').wait_for(state='hidden')
    pg.evaluate('document.exitPointerLock()')
    if scene in ('hold', 'throw'):
        pg.evaluate('holdMotionTrial()')
    if scene in ('rest', 'rolling', 'bounce'):
        pg.evaluate('([kind, side])=>setupMotionTrial(kind,side)', [scene, side])
    results, images = [], []
    for i in range(frames):
        view = default_view
        if scene in ('walk','side','hold') and i == 2:
            pg.keyboard.down('d' if scene in ('side','hold') else 'w')
        if scene in ('walk','side','hold') and i == 29:
            pg.keyboard.up('d' if scene in ('side','hold') else 'w')
        if scene == 'hold' and i in (12, 25):
            (pg.keyboard.down if i == 12 else pg.keyboard.up)('ArrowDown')
        if scene == 'run':
            if i == 1: pg.keyboard.press('w')
            if i == 4: pg.keyboard.down('w')
            if i == 31: pg.keyboard.up('w')
        if scene == 'glove' and i > 9:
            view = 'partner-original'
        if scene in ('rolling', 'rest') and side == 'player':
            if i == 0: pg.keyboard.down('ArrowDown')
            if i == 19:
                pg.keyboard.up('ArrowDown')
                pg.keyboard.press('e' if scene == 'rolling' else 'q')
        if scene == 'chain':
            if i in (0, 51): pg.keyboard.press('w')
            if i in (3, 54): pg.keyboard.down('w')
            if i in (11, 62): pg.keyboard.up('w');pg.keyboard.down('a')
            if i in (15, 66): pg.keyboard.up('a');pg.keyboard.down('d')
            if i in (19, 70): pg.keyboard.up('d');pg.keyboard.down('ArrowRight')
            if i in (27, 78): pg.keyboard.up('ArrowRight');pg.keyboard.down('ArrowDown');pg.keyboard.down('c')
            if i in (31, 82):
                pg.keyboard.press('ShiftLeft')
                pg.evaluate("setupMotionTrial('rest','player')")
                pg.keyboard.press('e')
            if i in (34, 85): pg.keyboard.up('ArrowDown');pg.keyboard.up('c');pg.keyboard.press('q')
            if i in (38, 89): pg.keyboard.press('Escape')
            if i in (40, 91):
                if pg.locator('#resumeBtn').is_visible(): pg.locator('#resumeBtn').press('Enter');pg.evaluate('document.exitPointerLock()')
            if i in (46, 97): pg.mouse.down()
            if i in (49, 100): pg.mouse.up()
        if scene == 'throw':
            if i == 10: pg.evaluate('startMotionDelivery()')
            if i == 15: pg.wait_for_function("V06.snapshot.actions.player !== 'preparing'", timeout=10000)
        if args.probe_only:
            pg.evaluate('motionSteps',step_ms)
        else:
            result = pg.evaluate('([ms,view])=>__advance(menuState==="play"?ms:0,view)', [step_ms, view])
            images.append(Image.open(io.BytesIO(base64.b64decode(result['png'].split(',')[1]))).convert('RGB'))
        probe=pg.evaluate('motionTrialProbe', side)
        probe['frame']=i
        if scene=='hold' and i in (24,42):
            probe['hand_overlap']=pg.evaluate('handOverlapProbe()')
        probe['motion_events']=[e for e in pg.evaluate('V06.trace.slice(-8)') if e['type'] not in ('near-hand','glove-angle')]
        results.append(probe)
    trace = pg.evaluate('V06.trace')
    pg.close()
    assert not errors, errors
    return results, images, [e for e in trace if e['type'] not in ('near-hand', 'glove-angle')]

with sync_playwright() as instance:
    browser = instance.chromium.launch(**browser_launch())
    manifests = {}
    picture_dir = args.out / 'motion-frames'
    picture_dir.mkdir(exist_ok=True)
    sources = [p.read_text() for p in (args.prior, candidate)]
    frame = 0
    failures=[]
    for spec in specs:
        if args.match and args.match not in spec[0]:
            continue
        paired = [shot(browser, src, spec) for src in sources]
        manifests[spec[0]] = []
        if spec[3] in ('rest','rolling','bounce','throw'):
            for label,(_,_,trace) in zip(('baseline','candidate'),paired):
                kinds={'release'} if spec[3]=='throw' else {'catch','edge'}
                if not any(e['type'] in kinds and e.get('side')==spec[4] and
                           (e.get('socketError',0)<=.0001) for e in trace):
                    failures.append(spec[0]+' / '+label)
        for pose, _, trace in paired:
            flags=[]
            for first, last in zip(pose, pose[1:]):
                dt=(last['sim']-first['sim'])/1000
                if dt==0: continue
                for joint,j in last['joints'].items():
                    for axes in ('local','world'):
                        check=check_pose(first['joints'][joint][axes],j[axes],dt,last['phase'])
                        if check:
                            flags.append(dict(joint=joint,axes=axes,frame=frame+last['frame'],previous_frame=frame+first['frame'],
                                              sim_ms=last['sim'],sample_dt_ms=dt*1000,side=spec[4],phase=last['phase'],
                                              recent_events=last['motion_events'],**check))
                        hip=[x['hip'][1] for x in pose]
            stance={}
            for leg in ('L','R'):
                pairs=[(a['feet'][leg],b['feet'][leg]) for a,b in zip(pose,pose[1:])
                       if leg in a['feet'] and leg in b['feet'] and not a['feet'][leg]['swing'] and not b['feet'][leg]['swing']]
                def horizontal(a,b):
                    return math.hypot(a[0]-b[0],a[2]-b[2])
                stance[leg]=dict(ankle_travel_m=sum(horizontal(a['p'],b['p']) for a,b in pairs),
                                 anchor_travel_m=sum(horizontal(a['anchor'],b['anchor']) for a,b in pairs if a.get('anchor') and b.get('anchor')),
                                 pairs=len(pairs))
            manifests[spec[0]].append(dict(probes=pose,trace=trace,flags=flags,stance=stance,hip_height_range_m=max(hip)-min(hip)))
        print(spec[0], [[e.get('type')+':'+str(e.get('side')) for e in result[2] if e['type'] in ('catch','edge','release','pickup-expired')] for result in paired], flush=True)
        for left, right in zip(*(r[1] for r in paired)):
            w, h = left.size
            panel = Image.new('RGB', (w*2, h+25))
            panel.paste(left, (0,25));panel.paste(right,(w,25))
            draw = ImageDraw.Draw(panel)
            draw.text((6,5), 'Previous 0.7.2.1 | '+spec[0], fill='white')
            draw.text((w+6,5), 'Updated 0.7.2.1 | '+spec[0], fill='white')
            panel.save(picture_dir/f'{frame:04d}.jpg',quality=88)
            frame += 1
        (args.out/'motion-progress.json').write_text(json.dumps(dict(step_ms=step_ms,trials=manifests)))
    browser.close()
(args.out/'motion-pass.json').write_text(json.dumps(dict(hashes=[hashlib.sha256(s.encode()).hexdigest() for s in sources], step_ms=step_ms, trials=manifests),indent=2))
if not args.no_video and not args.probe_only: subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate',str(1000//step_ms),'-i',str(picture_dir/'%04d.jpg'),'-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p',str(args.out/'캐치볼-0.7.2.1-모션-전후.mp4')],check=True)

if failures: raise SystemExit("Failed fixtures: "+", ".join(failures))
