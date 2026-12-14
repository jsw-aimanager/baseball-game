import sys,json,statistics as st
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('evidence083');out.mkdir(exist_ok=True)
def run(b,ver,d,side=False,walk=False,video=False):
 src=Path('game/캐치볼-0.8.'+ver+'.html').read_text('utf8')
 label='pre-'+('film-' if video else '')+ver+'-'+str(d)+('-side' if side else '')+('-walk' if walk else '')
 if ver=='3':src=src.replace('// Chorded mouse buttons',Path('warm083.js').read_text('utf-8-sig')+'\n// Chorded mouse buttons')
 ctx=b.new_context(viewport=dict(width=1280,height=720),**(dict(record_video_dir=str(out),record_video_size=dict(width=1280,height=720)) if video else {}))
 p=ctx.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.route('http://localhost:8071/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=src))
 p.goto('http://localhost:8071/')
 p.set_default_timeout(9000)
 p.wait_for_function('!!window.V06')
 gpu=p.evaluate("""()=>{let g=document.querySelector('#legacy3d').getContext('webgl2');return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}""")
 print(gpu,errors,flush=True)
 if video:p.screenshot(path=str(out/(label+'-menu.png')))
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',str(d));p.fill('#session-seed','15')
 p.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
 p.click('#cfgBack')
 p.evaluate("""()=>{window.frames083=[];let tick=V06.tick;V06.tick=function(t){let a=performance.now();tick.call(this,t);let end=performance.now(),s=this.snapshot;if(s.sim>0)frames083.push([t,end-a,s.sim,s.accumulator,s.owner,s.phase,...s.p,s.feet.vx,s.feet.vz,s.stance.pocket[1],end])}}""")
 for trial in range(1 if video or walk else 2):
  p.evaluate('frames083.length=0')
  if trial:p.evaluate('V06.start();frames083.length=0')
  else:p.click('#startBtn')
  if side:p.keyboard.press('v')
  if walk:
   p.keyboard.press('w');p.wait_for_timeout(105);p.keyboard.down('w');p.wait_for_timeout(430);p.keyboard.up('w');
   if video:p.keyboard.down('s');p.wait_for_timeout(130);p.keyboard.up('s')
   p.keyboard.down('a');p.wait_for_timeout(230);p.keyboard.up('a')
  else:p.keyboard.press('r')
  p.wait_for_function("V06.trace.some(e=>e.type==='release')")
  p.wait_for_function("V06.snapshot.owner==='player'||V06.snapshot.sim-V06.trace.find(e=>e.type==='release').t>1250")
  if video or walk:p.screenshot(path=str(out/(label+'.png')))
  if p.evaluate("V06.snapshot.owner==='player'"):
   p.wait_for_timeout(400);p.mouse.down();p.wait_for_timeout(360);p.mouse.up();p.wait_for_timeout(2400)
  rec=p.evaluate("({frames:frames083,trace:V06.trace,near:V06.camera.near,fov:V06.camera.fov})")
  rec.update(stats=p.evaluate('V06.stats083||null'),gpu=gpu,errors=errors,browser=b.version)
  (out/(label+'-'+str(trial)+'.json')).write_text(json.dumps(rec))
  rows=rec['frames'];dt=sorted(y[0]-x[0] for x,y in zip(rows,rows[1:]))
  print(label,trial,len(dt),round(st.mean(dt),2),round(dt[int(len(dt)*.95)],2),round(max(dt),2),set(e['type'] for e in rec['trace']),errors,flush=True)
 ctx.close()
 if video:p.video.save_as(out/(label+'.webm'))
if __name__=='__main__':
 with sync_playwright() as api:
  b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
  for arg in sys.argv[1:]:
   v,d,*flags=arg.split('-');run(b,v,int(d),'s' in flags,'w' in flags,'v' in flags)
  b.close()