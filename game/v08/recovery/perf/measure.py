from pathlib import Path
import sys,os,json,statistics as st,math,hashlib
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]/'v0721/tests'))
from browser_setup import browser_launch
path=Path(os.getenv('TARGET',D.parents[1]/'catchball-0.8.1.html')).resolve()
def instrument(s):
 def sub(a,b):
  nonlocal s
  assert s.count(a)==1,a
  s=s.replace(a,b)
 sub('window.V06={humanBodies',"""window.framesLog=[];let rg=0,bodyCost=0;
 const gl=renderer.getContext(),dbg=gl.getExtension('WEBGL_debug_renderer_info');
 window.gpuName=dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER);
 window.V06={humanBodies""")
 sub('tick(real){const now=clock(real);','tick(real){const a0=performance.now(),tick0=ticks;rg=bodyCost=0;const now=clock(real);')
 sub("updateRig('player',h*4);updateRig('partner',h*4);\n poseHumans();","const t0=performance.now();updateRig('player',h*4);updateRig('partner',h*4);const t1=performance.now();rg+=t1-t0;poseHumans();bodyCost+=performance.now()-t1;")
 sub('accumulator-=.002}}last=now;', 'accumulator-=.002}}const a1=performance.now();last=now;')
 sub('renderer.render(scene6,camera)},get snapshot()',"""const a2=performance.now();if(!window.noDraw||!running)renderer.render(scene6,camera);
 const a3=performance.now();if(running)framesLog.push({real,a0,sim,n:ticks-tick0,loop:a1-a0,rg,bodyCost,setup:a2-a1,submit:a3-a2,end:a3,backlog:accumulator,phase:ball.phase});
 },get snapshot()""")
 return s
def report(r):
 t=r['rows'];a=t[:-1];wall=t[-1]['a0']-a[0]['a0'];s=t[-1]['sim']-a[0]['sim']
 delta=[b['a0']-v['a0'] for v,b in zip(a,t[1:])]
 avg=lambda k:round(st.mean(v[k] for v in a),2)
 return dict(fps=round(len(a)*1000/wall,2),ratio=round(s/wall,3),p50=round(st.median(delta),2),p95=round(sorted(delta)[math.ceil(.95*len(delta))-1],2),mean=round(st.mean(delta),2),**{k:avg(k) for k in ['loop','rg','bodyCost','setup','submit','n']},outside=round(st.mean(b['a0']-v['end'] for v,b in zip(a,t[1:])),2),loopMsPerSimSec=round(500*sum(x['loop'] for x in a)/sum(x['n'] for x in a),2))
if __name__=='__main__':
 src=path.read_text(encoding='utf8')
 html=instrument(src)
 with sync_playwright() as api:
  opts={'channel':'msedge','headless':False} if os.name=='nt' else browser_launch()
  b=api.chromium.launch(**opts)
  for name in sys.argv[1:]:
   p=b.new_page(viewport={'width':570,'height':420},device_scale_factor=1)
   err=[];p.on('pageerror',lambda e:err.append(str(e)))
   url='http://127.0.0.1:8149/profile.html'
   p.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=html) if r.request.url==url else r.abort())
   p.goto(url);p.wait_for_function('!!window.V06')
   p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed','15');p.select_option('#shadow-mode','off');p.click('#cfgBack')
   p.evaluate('v=>window.noDraw=v','skip' in name)
   p.wait_for_function('!document.querySelector("#startBtn").disabled');p.click('#startBtn')
   p.wait_for_function('framesLog.at(-1)?.sim>=6000',timeout=100000)
   r=p.evaluate('()=>({gpu:gpuName,rows:framesLog,trace:V06.trace.filter(e=>["release","pocket-contact","catch","edge"].includes(e.type))})')
   r.update(version=b.version,sha=hashlib.sha256(path.read_bytes()).hexdigest(),errors=err,options=opts)
   (D/(name+'.json')).write_text(json.dumps(r));print(name,r['gpu'],report(r),[e['type'] for e in r['trace']],err,flush=True);p.close()
  b.close()
