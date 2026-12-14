from playwright.sync_api import sync_playwright
from pathlib import Path
import math,sys,json,base64
out=Path('visLogs');out.mkdir(exist_ok=True)
def take(b,case):
 v,d,shadow,kind=case.split('_');film=kind in ['film','basic','detail','miss','minus','slow','zero','gyro']
 f=Path({'pre':'shipped083','hf':'hot','park':'vis','flat':'vis'}[v]+'/release/0.8.3/캐치볼-0.8.3.html')
 ctx=b.new_context(offline=True,viewport={'width':1280,'height':720},**(dict(record_video_dir=str(out/'video'),record_video_size={'width':1280,'height':720}) if film else {}))
 p=ctx.new_page();p.set_default_timeout(16000);errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)[:160]));p.on('console',lambda m:errors.append(m.text[:300]) if m.type=='error' else None)
 p.goto(f.resolve().as_uri());p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',d);p.fill('#session-seed','15')
 p.evaluate("""([v,shadow,kind])=>{
 let id=k=>document.getElementById(k),put=(k,val)=>id(k).value=val;
 for(let who of ['player','partner']){
 put('pitch-'+who+'-rpm',kind==='zero'?0:kind==='slow'?450:2400);
 put('control-'+who+'-gain',2);
 for(let k of ['rightCm','upCm','radiusCm'])put('control-'+who+'-'+k,0);
 }
 put('pitch-player-speed',64);put('pitch-partner-speed',v==='pre'?100:82);
 put('pitch-partner-axis',kind==='minus'?-180:0);put('pitch-partner-gyro',kind==='gyro'?90:0);
 if(kind==='miss')put('control-partner-rightCm',80);
 if(id('stat-mode')){put('stat-mode',['detail','miss'].includes(kind)?'detail':kind==='basic'?'basic':'off');id('stat-mode').onchange()}
 if(!['detail','basic','miss'].includes(kind)){
 const css=document.createElement('style');css.innerHTML='body[data-catchball-view=play]>:not(canvas){visibility:hidden!important}';document.head.append(css)}
 }""",[v,shadow,kind]);p.select_option('#shadow-mode',shadow);p.click('#cfgBack')
 p.evaluate("""([film,v])=>{
 const {camera:c,scene}=V06,mesh=scene.children.find(o=>o.geometry?.parameters?.radius===V06.physics.R);
 if(!mesh)throw Error('ball mesh');
 let canvas=document.querySelector('#legacy3d'),ctx=canvas.getContext('webgl2');
 window.probeV={fr:[],labels:[],gpu:ctx.getParameter(ctx.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),size:[canvas.width,canvas.height]};
 window.pngs={};let tick=V06.tick,prev='',id=0;
 V06.tick=function(t){tick.call(this,t);let s=this.snapshot;if(s.sim<=0)return;
 let r=this.trace.find(e=>e.type==='release'),ms=r?s.sim-r.t:-1;
 const z=-mesh.position.clone().applyMatrix4(c.matrixWorldInverse).z,diam=720*this.physics.R*c.projectionMatrix.elements[5]/z;
 let label=document.querySelector('#cornerDay')?.innerText||'';
 if(label!==prev){probeV.labels.push([s.sim,label,s.v,s.w]);prev=label}
 probeV.fr.push([t,performance.now(),s.sim,s.accumulator,s.owner,s.phase,z,diam,mesh.scale.x,ms,s.p,s.w,mesh.quaternion.toArray()]);
 if(film&&['film','minus','zero','slow','gyro'].includes(window.kindV)){
 const targets=[[-1,'stand'],[0,'release'],[window.mid,'mid'],[window.mid*2-44,'near']];
 for(const [time,key] of targets)if(!pngs[key]&&ms>=time&&(ms>=0||s.sim>=380)){
 let a=document.createElement('canvas');a.width=canvas.width;a.height=canvas.height;a.getContext('2d').drawImage(canvas,0,0);pngs[key]=a}
 }
 }
 }""",[film,v])
 p.evaluate('([k,m])=>{window.kindV=k;window.mid=m}',[kind,165 if d=='8' else 356])
 p.click('#startBtn');p.keyboard.press('r')
 p.wait_for_function("V06.trace.some(e=>e.type==='release')");p.wait_for_function("V06.snapshot.owner==='player'||V06.snapshot.sim-V06.trace.find(e=>e.type==='release').t>1000")
 if p.evaluate("V06.snapshot.owner==='player'"):
  p.wait_for_timeout(230);p.mouse.down();p.wait_for_timeout(1040);p.mouse.up()
  p.wait_for_function("V06.trace.filter(e=>e.type==='release').length>1")
  p.wait_for_function("V06.snapshot.owner==='partner'||V06.snapshot.sim-V06.trace.filter(e=>e.type==='release')[1].t>1100")
 p.wait_for_timeout(180)
 a=p.evaluate('({...probeV,trace:V06.trace})');a['errors']=errors
 (out/(case+'.json')).write_text(json.dumps(a,ensure_ascii=False),encoding='utf8')
 if film:
  p.screenshot(path=out/(case+'.png'))
  for name,blob in p.evaluate("Object.entries(pngs).map(([k,a])=>[k,a.toDataURL().split(',')[1]])"):(out/(case+'-'+name+'.png')).write_bytes(base64.b64decode(blob))
 ctx.close()
 if film:p.video.save_as(out/(case+'.webm'))
 fr=a['fr'];g=sorted(y[0]-x[0] for x,y in zip(fr,fr[1:]) if x[2]>250)
 print(case,[round(g[math.ceil(len(g)*q)-1],1) for q in [.95,.99,1]],[(e['type'],e['t']) for e in a['trace'] if e['type'] in ['release','pocket-contact']],errors[:1],flush=True)
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 for case in sys.argv[1:]:take(b,case)
 b.close()