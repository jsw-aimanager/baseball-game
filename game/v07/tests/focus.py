"""Actual-input motion/contact trials with read-only instrumentation and inspection rendering."""
from browser_setup import browser_launch
from playwright.sync_api import sync_playwright
from pathlib import Path
import argparse,json,hashlib,math,time,os,re,base64
A=argparse.ArgumentParser();A.add_argument('--html',type=Path);A.add_argument('--out',type=Path);A.add_argument('--suite',choices=['motion','low','shift'],default='motion');A.add_argument('--only');args=A.parse_args()
ROOT=Path(__file__).resolve().parents[3];HTML=args.html or ROOT/'game/캐치볼-0.7.html';OUT=args.out or ROOT/'game/v07/evidence/focus';OUT.mkdir(parents=True,exist_ok=True)
source=HTML.read_text();sha=hashlib.sha256(HTML.read_bytes()).hexdigest();three=re.findall(r"import \* as T from '([^']+)'",source)[-1]
# This injected callback only reads the completed rig; it changes no simulation state.
needle="if(action?.kind==='recover'&&age>=.28)a.action=null;"
if needle not in source:needle="if(action?.kind==='recover'&&age>=.20)a.action=null;"
probe="""window.__focusSample?.(side,{t:sim,action:action?.kind||null,age,phase:throwPhase,low,power:action?.power,owner:ball.owner,attachment:ball.attachment,ball:arr(ball.p),grip:arr(wp(r.grip)),pocket:arr(wp(r.pocket)),root:arr(r.root.position),world:Object.fromEntries(['Lupper_arm','Lforearm','Lhand','Rhand','hips','waist','chest'].map(n=>[n,r.bones[n].getWorldQuaternion(new T.Quaternion()).toArray()])),local:Object.fromEntries(['Lupper_arm','Lforearm','Lhand','Rhand'].map(n=>[n,r.bones[n].quaternion.toArray()])),feet:Object.fromEntries(['L','R'].map(n=>[n,{p:arr(wp(r.bones[n+'foot'])),target:arr(footState.get(r)?.feet[n]?.p||wp(r.bones[n+'foot'])),swing:!!footState.get(r)?.feet[n]?.swing,knee:arr(wp(r.bones[n+'shin'])),hip:arr(wp(r.bones[n+'thigh']))}])),glove:{...r.gloveTelemetry}});"""
assert source.count(needle)==1;instrumented=source.replace(needle,needle+probe)
if args.suite!='motion':instrumented=instrumented.replace('renderer.shadowMap.enabled=true','renderer.shadowMap.enabled=false').replace('renderer.setSize(innerWidth,innerHeight,false)','renderer.setSize(320,240,false)')
# Use the same physical release and simulation for both C trials: crouch until prepare,
# then only the standing trial releases C. Initial states are compared in the result.
trials=['weak','strong','full','low-short'] if args.suite=='motion' else ['stand','crouch'] if args.suite=='low' else ['none','margin0','margin5','window0','window300']
if args.only:trials=[args.only]
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch());results=[]
 for mode in trials:
  ctx=b.new_context(viewport={'width':640,'height':480},offline=True,**({'record_video_dir':str(OUT/'raw'),'record_video_size':{'width':640,'height':480}} if os.getenv('CATCHBALL_RECORD')=='1' else {}));pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  try:
   pg.set_content(instrumented);pg.wait_for_function('!!window.V06');pg.click('#cfgBtn');pg.fill('#distanceNumber','16' if args.suite=='shift' else '8');pg.fill('#session-seed','15');pg.get_by_text('나와 파트너의 투구 변수',exact=True).click();pg.get_by_text('나의 송구',exact=True).click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-player-rpm','2000');pg.fill('#pitch-partner-rpm','1800')
   if args.suite=='shift':
    pg.get_by_text('개발용 Shift 포구 조절',exact=True).click();pg.fill('#parry-correction-cm','0' if mode=='margin0' else '5');pg.fill('#parry-window-ms','0' if mode=='window0' else '300');pg.locator('#parry-window-ms').press('Tab')
   pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_function("V06.trace.some(e=>e.type==='lock'&&e.locked)");pg.evaluate('document.exitPointerLock()');pg.mouse.move(320,240);cursor=[320,240]
   if args.suite=='motion':pg.evaluate("""async src=>{const T=await import(src);window.focusSamples=[];window.__focusSample=(side,s)=>{focusSamples.push({side,...s});if(side==='player'&&window.focusDraw){let key;if(s.action==='extract')key='transfer';if(s.action==='delivery')for(const [n,v] of [['load',.25],['release',.52],['follow',.75]])if(s.phase>=v&&!focusCaptures[n]){key=n;break}if(key&&!focusCaptures[key]){focusDraw();focusCaptures[key]={png:window.focusCanvas.toDataURL(),sample:s}}const closeKey=s.action==='extract'&&s.age>.20?'transfer-close':s.action==='delivery'&&s.phase>.06?'grip-close':null;if(closeKey&&!focusCaptures[closeKey]){const old=focusView;focusView=closeKey==='grip-close'?'grip':'close';focusDraw();focusCaptures[closeKey]={png:focusCanvas.toDataURL(),sample:s};focusView=old}}};window.focusCaptures={};window.focusView='side';window.focusLabel='';const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(640,480);r.domElement.style.cssText='position:fixed;inset:0;width:100%;height:100%;opacity:1;pointer-events:none;z-index:100';document.body.append(r.domElement);window.focusCanvas=r.domElement;const c=new T.PerspectiveCamera(42,640/480,.02,100);c.layers.enable(1);const lab=document.createElement('div');lab.style.cssText='position:fixed;left:10px;top:10px;z-index:101;color:white;background:#000a;font:14px monospace;padding:8px;pointer-events:none';document.body.append(lab);const draw=window.focusDraw=()=>{const a=V06.player,root=a.root.position,s=V06.snapshot,ms=focusSamples.filter(x=>x.side==='player').at(-1);let target=root.clone().add(new T.Vector3(0,.96,0));if(focusView==='grip'){target=a.grip.getWorldPosition(new T.Vector3());c.position.copy(target).add(new T.Vector3(.28,.17,-.46))}else if(focusView==='close'){target=a.pocket.getWorldPosition(new T.Vector3()).lerp(a.grip.getWorldPosition(new T.Vector3()),.5);c.position.copy(target).add(new T.Vector3(.36,.24,-.58))}else c.position.copy(root).add(new T.Vector3(2.1,1.55,-2.6));c.lookAt(target);const arms=a.root.children.filter(o=>o.isSkinnedMesh&&o!==a.mesh),vis=arms.map(o=>o.visible);arms.forEach(o=>o.visible=false);r.render(V06.scene,c);arms.forEach((o,i)=>o.visible=vis[i]);lab.textContent=focusLabel+' | sim '+s.sim+'ms | '+(ms?.action||'hold')+' '+(ms?.phase||0).toFixed(3);};const animate=()=>{draw();requestAnimationFrame(animate)};animate()}""",three)
   else:pg.evaluate("window.focusSamples=[];window.__focusSample=(side,s)=>focusSamples.push({side,...s});window.focusCaptures={};window.focusView='side';window.focusLabel=''")
   pg.evaluate('(s)=>focusLabel=s',mode)
   def aim(yaw,pitch):
    for _ in range(8):
     v=pg.evaluate('V06.snapshot.view');dx=(yaw-v['yaw'])/.003;dy=(pitch-v['pitch'])/.0025
     if abs(dx)+abs(dy)<.65:break
     nx=max(8,min(632,cursor[0]+max(-240,min(240,dx))));ny=max(8,min(472,cursor[1]+max(-210,min(210,dy))));pg.mouse.move(nx,ny);cursor[:]=[nx,ny]
   if args.suite=='shift':aim(.48,.2975)
   if args.suite=='low':
    pg.keyboard.down('c');pg.wait_for_function('V06.snapshot.stance.low>.6499');pg.wait_for_timeout(500)
   pg.wait_for_function('V06.snapshot.sim>2300');pg.wait_for_timeout(600)
   for _ in range(8):
    pg.keyboard.press('g');pg.wait_for_timeout(250)
    if pg.evaluate("V06.trace.some(e=>e.type==='prepared'&&e.side==='partner')"):break
   pg.wait_for_function("V06.trace.some(e=>e.type==='prepared'&&e.side==='partner')")
   if mode=='stand':pg.keyboard.up('c')
   pg.wait_for_function("V06.snapshot.phase==='flight'")
   if args.suite!='shift':predicted=pg.evaluate("""()=>{const s=V06.snapshot,p=V06.trace.filter(e=>e.type==='release').at(-1).params;let v={t:0,distance:0,p:s.p,v:s.v,q:s.q};for(let i=0;i<1500&&v.p[2]<-.45;i++)v=V06.physics.step(v,.002,{...p,ground:false,angularVelocity:s.w});return v.p}""")
   if args.suite=='low':
    # Same fixed view for both; C is the sole receiving difference.
    aim(.15,-.40)
   elif args.suite!='shift':
    offset=.15 if args.suite=='shift' else 0
    yaw=math.asin(max(-.8,min(.8,(predicted[0]-.16+offset)/.55)));pitch=math.asin(max(-.8,min(.8,(1.38-predicted[1])/.55)))/.89;aim(yaw,max(-.6,min(1.1,pitch)))
   if args.suite=='shift' and mode!='none':
    pg.wait_for_function("V06.snapshot.owner===null&&V06.snapshot.phase==='flight'&&V06.snapshot.v[2]>0&&V06.snapshot.p[2]<-.45&&( -.45-V06.snapshot.p[2])/V06.snapshot.v[2]<.25",polling=1,timeout=6000)
    pg.keyboard.press('Shift')
   if args.suite!='motion':
    pg.wait_for_timeout(1300);pg.screenshot(path=str(OUT/f'{mode}.png'))
   else:
    pg.wait_for_function("V06.snapshot.owner==='player'",timeout=7000);pg.wait_for_timeout(500);pg.evaluate("focusView='close'");pg.wait_for_timeout(200);pg.screenshot(path=str(OUT/f'{mode}-hold-close.png'))
    pg.mouse.move(320,240);cursor[:]=[320,240]
    for _ in range(25):
     v=pg.evaluate('V06.snapshot.view');dx=-v['yaw'];dy=-.07-v['pitch']
     if abs(dx)+abs(dy)<.025:break
     key=('ArrowRight' if dx>0 else 'ArrowLeft') if abs(dx)>.02 else ('ArrowDown' if dy>0 else 'ArrowUp');duration=min(120,max(10,abs(dx if abs(dx)>.02 else dy)/(1.6 if abs(dx)>.02 else .8)*1000-10));pg.keyboard.down(key);pg.wait_for_timeout(duration);pg.keyboard.up(key)
    
    if mode=='low-short':pg.keyboard.down('c');pg.wait_for_function('V06.snapshot.stance.low>.64')
    pg.evaluate("focusCaptures={};focusView='side'")
    if mode=='full':
     pg.evaluate("window.focusInputs=[];for(const t of ['pointerdown','mousedown','pointermove','pointerup','mouseup'])window.addEventListener(t,e=>focusInputs.push({type:t,button:e.button,buttons:e.buttons,target:e.target.id||e.target.tagName,pointer:e.pointerId}),true)");pg.mouse.down(button='right')
    pg.mouse.down();pg.wait_for_timeout(5 if mode in ['weak','low-short','full'] else 650);pg.mouse.up()
    pg.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='player')",timeout=8000)
    if mode=='full':pg.mouse.up(button='right')
    pg.wait_for_timeout(650);pg.screenshot(path=str(OUT/f'{mode}-follow.png'))
   captures=pg.evaluate('focusCaptures')
   for key,v in captures.items():
    (OUT/f'{mode}-{key}.png').write_bytes(base64.b64decode(v.pop('png').split(',')[1]))
   result={'mode':mode,'suite':args.suite,'html_sha256':sha,'probe_html_sha256':hashlib.sha256(instrumented.encode()).hexdigest(),'read_only_instrumentation':True,'state':pg.evaluate('V06.snapshot'),'trace':pg.evaluate('V06.trace'),'samples':pg.evaluate('focusSamples'),'captures':captures,'errors':errors,'browser':b.version}
   (OUT/f'{mode}.json').write_text(json.dumps(result));assert not errors,errors;results.append({'mode':mode,'owner':result['state']['owner'],'errors':errors,'releases':[e for e in result['trace'] if e['type']=='release']});print(results[-1],flush=True)
  except Exception as e:
   pg.screenshot(path=str(OUT/f'{mode}-FAIL.png'));(OUT/f'{mode}-FAIL.txt').write_text(str(e));(OUT/f'{mode}-FAIL.json').write_text(json.dumps({'state':pg.evaluate('V06.snapshot'),'trace':pg.evaluate('V06.trace'),'samples':pg.evaluate('focusSamples'),'inputs':pg.evaluate('window.focusInputs||[]'),'charge':pg.evaluate('({charge,aiming,focusPointerId,menuState})')}));print('FAIL',mode,str(e)[:300],flush=True);raise
  finally:
   video=pg.video;pg.close();ctx.close()
   if video:video.save_as(str(OUT/f'{mode}.webm'))
 b.close()
(OUT/'summary.json').write_text(json.dumps(results,indent=2))
if not args.only and args.suite=='low':
 rows={r['mode']:r for r in results};assert rows['stand']['owner'] is None and rows['crouch']['owner']=='player',results
 a,b=[next(e for e in rows[n]['releases'] if e['side']=='partner') for n in ['stand','crouch']]
 assert math.dist(a['p'],b['p'])<1e-4 and math.dist(a['v'],b['v'])<1e-4,'paired low-ball release differs'
if not args.only and args.suite=='shift':
 rows={r['mode']:r for r in results};assert all(rows[n]['owner'] is None for n in ['none','margin0','window0']),results
 assert all(rows[n]['owner']=='player' for n in ['margin5','window300']),results
if args.suite=='motion':
 for r in results:
  releases=[e for e in r['releases'] if e['side']=='player'];assert len(releases)==1 and releases[0]['socketError']<1e-7,r

