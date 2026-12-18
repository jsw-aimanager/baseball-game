from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,os,tempfile
from argparse import ArgumentParser
opts=ArgumentParser()
opts.add_argument('scenario',choices=['catch','shift','pics','support','reverse','base'])
args=opts.parse_args()
d=Path.cwd()
base='base' in sys.argv
f=Path(__file__).resolve().parent/('Catchball-0.8.5-Q-audio-pause.html' if base else 'Bullpen-0.1.1-3D.html')
s=Path(f).read_text().replace('s.disconnect();g.disconnect()};s.start();','s.disconnect();g.disconnect()};s.start();(window.played??=[]).push([sim,kind])')
script=r"""
window.probe={step(n){for(let i=0;i<n;i++){
 if(queuedSetup)queuedSetup('render submitted');step(.002)
}},snap(){
 const a=actors.player,r=player,act=actors.partner.action,body=humanBodies.partner;
 const pose=Object.fromEntries(['Hips','Spine2','RightShoulder','RightArm','RightForeArm','RightHand','LeftFoot','RightFoot','LeftUpLeg','LeftLeg','LeftToeBase','RightToeBase','RightUpLeg','RightLeg'].map(k=>[k,arr(wp(body.body.skeleton.getBoneByName(k)))]));
 return {t:sim,pos:arr(ball.p),v:arr(ball.v),a:arr(a.armTarget||new T.Vector3()),ch:arr(wp(player.bones.chest)),r:arr(wp(r.pocket)),p:arr(contactFrame('player').position),n:arr(contactFrame('player').normal),phase:ball.phase,id:ball.id,owner:ball.owner,kind:act?.kind,age:act?(sim-act.at)/1000/act.duration:0,pose,axis:typeof pen==='object'?pen.axis:null,down:typeof pen==='object'?pen.down:null,rx:a.reflex?.goal,hand:arr(contactFrame('partner','bare').position)}
},render(side=false){
 camera.position.copy(eye6());camera.rotation.order='YXZ';camera.rotation.set(-.89*cameraLookTarget,-cameraYaw,0);camera.layers.set(0);
 if(side==='front'){camera.position.set(0,1.1,-targetDistance+4.6);camera.lookAt(0,1.15,-targetDistance)}else if(side){camera.layers.enable(1);camera.position.set(-3.2,1.2,-targetDistance+.8);camera.lookAt(0,1.2,-targetDistance+.8)}
 player.root.visible=partner.root.visible=ballMesh.visible=true;arms.visible=!side;ballMesh.position.copy(ball.p);ballMesh.quaternion.fromArray(ball.q);updateProjectionForViewport();landscape();hud083();statsDay();renderer.render(scene6,camera)
},move(x,y=0){canvas.dispatchEvent(new PointerEvent('pointermove',{pointerType:'mouse',movementX:x,movementY:y}))},
go(){readyAt=sim;lastGazeMove=-1000;lastPlayerStep=-1000},
shift(){beginAssist(sim)},events(){return trace.filter(e=>['presentation','release','edge','catch','new-ball','parry','transfer-failed','ground'].includes(e.type))}};
"""
s=s.replace('window.V06={stats083',script+'window.V06={stats083').replace('tick(real){const now=clock(real);','tick(real){if(running)return;const now=clock(real);')
scratch=tempfile.TemporaryDirectory()
tmp=Path(scratch.name)/'copy.html';tmp.write_text(s)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME') or None,args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':640,'height':360},offline=True)
 p.on('pageerror',lambda e:print('ERR',str(e)[:120],flush=True))
 p.goto(tmp.resolve().as_uri())
 p.wait_for_function('!!window.V06')
 def ev(s):return p.evaluate(s)
 ev("""()=>{for(let [k,v] of Object.entries({'session-seed':15,'pitch-partner-speed':100,'pitch-partner-rpm':2000,'control-partner-upCm':0,'control-partner-gain':2,'control-partner-radiusCm':0})){document.getElementById(k).value=v}}""")
 p.click('#startBtn')
 ev('probe.step(220)')
 if args.scenario in ('base','reverse'):
  result=[]
  for i,(dx,n) in enumerate([(0,0),(50,1),(-1,1),(0,8),(0,60),(-1,1),(0,8)]):
   ev(f"probe.move({dx});probe.step({n});probe.render()")
   cur=ev("()=>{let v=probe.snap();const pt=V06.camera.position.clone().fromArray(v.p).project(V06.camera);return [v.t,v.p[0],(pt.x+1)*320,v.a[0]]}")
   result.append(cur)
   if i in [1,2,4,5]:p.screenshot(path='rev'+str(base)+str(i)+'.png')
  print('response',result,flush=True)
  ev("probe.shift();probe.shift();probe.step(5)")
  print('shift',ev("probe.events()"))
  print('opts',ev("""()=>Array.from(document.querySelectorAll('input,select')).map(a=>a.id).filter(Boolean).sort().join(' ')"""))
  print('hud',ev("document.querySelector('#stat-mode').value"))
  p.keyboard.press('h')
  print('hud2',ev("document.querySelector('#stat-mode').value"))
  b.close()
  sys.exit(0)
 samples=ev("""()=>{let a=[probe.snap()];for(let [x,n] of [[50,1],[-1,1],[0,15],[1,1],[0,60],[-50,70]]){probe.move(x);probe.step(n);a.push(probe.snap())}return a}""")
 print('rev',[(v['t'],*[round(v[k][0],6) for k in ['a','r','p']]) for v in samples],flush=True)
 print('body',samples[-1]['ch'],samples[-1]['p'],samples[-1]['n'],flush=True)
 ev('probe.go();probe.step(170)')
 p.wait_for_timeout(150)
 print(ev('V06.snapshot.actions'))
 if args.scenario=='support':
  rows=[]
  for t in [1480,1562,1596,1620,1676,1728,1780,1990,2054,2110]:
   rows.extend(ev(f'()=>{{let r=[];while(V06.snapshot.sim<{t}){{probe.step(1);r.push(probe.snap())}}return r}}'))
   if t in (1562,1596,1728,2054):
    for name,side in [('side','true'),('front',"'front'"),('eye','false')]:
     ev('probe.render('+side+')')
     p.screenshot(path=name+str(t)+'.png')
  Path('support.json').write_text(json.dumps(rows))
  import math
  planted=[r for r in rows if r['kind']=='delivery' and .395<=r['age']<=.77]
  assert planted and planted[0]['age']<.397 and planted[-1]['age']>.768
  for k in ('LeftFoot','LeftToeBase'):
   ref=planted[0]['pose'][k]
   shift=max(math.dist(ref,r['pose'][k]) for r in planted)
   print(k,len(planted),'peak drift mm',shift*1000)
   assert shift<1e-6
  for a,z in [('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('RightArm','RightForeArm'),('RightForeArm','RightHand')]:
   lengths=[math.dist(r['pose'][a],r['pose'][z]) for r in rows]
   assert max(lengths)-min(lengths)<1e-6
  assert any(e['type']=='release' and e['socketError']<1e-6 for e in ev('probe.events()'))
  b.close()
  sys.exit(0)
 frames=[]
 for i in range(90):
  if i==15 and 'catch' in sys.argv:ev('probe.move(0,-438)')
  if i==29 and 'shift' in sys.argv:ev('probe.shift();probe.shift()')
  if 'pics' in sys.argv and i in [6,12,16,19,22,26]:
   for side in (['true','false'] if i in [12,16] else ['true']):
    ev('probe.render('+side+')')
    p.screenshot(path='web'+side+str(i)+'.png')
  row=ev('()=>{probe.step(20);return probe.snap()}')
  if i%5==0: print([row[k] for k in ['t','kind','down']],[[round(x,3) for x in row[k]] for k in ['a','p','pos']],flush=True)
  frames.append(row)
 print('audio',ev('window.played'),flush=True)
 Path('rows'+sys.argv[1]+'.json').write_text(json.dumps(dict(rev=samples,rows=frames,events=ev('probe.events()'))))
 if 'catch' in sys.argv and ev("V06.snapshot.owner==='player'"):
  p.mouse.down();p.wait_for_timeout(500);p.mouse.up()
  ev('probe.step(155)');p.wait_for_timeout(150);ev('probe.step(640)')
  print('returned',ev('[V06.snapshot.phase,V06.snapshot.owner,probe.events().map(e=>[e.type,e.side])]'))
 b.close()
