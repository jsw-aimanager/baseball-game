from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,statistics as st
out=Path('directStart');out.mkdir(exist_ok=True)
def get(ver):
 return Path('game/캐치볼-0.8.'+{'old':'2','rc1':'3','rc2':'3-RC2'}[ver]+'.html').read_text('utf8')
def session(b,src,d):
 p=b.new_page(viewport=dict(width=1280,height=720))
 p.set_default_timeout(10000)
 p.on('pageerror',lambda e:print(e,flush=True))
 p.route('http://localhost:8108/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=src))
 p.add_init_script("window.tasks=[];new PerformanceObserver(list=>{for(let e of list.getEntries())tasks.push([e.startTime,e.duration])}).observe({type:'longtask',buffered:true})");p.goto('http://localhost:8108/');p.wait_for_function('!!window.V06')
 p.evaluate("""d=>{document.getElementById('distanceNumber').value=d;document.getElementById('distanceNumber').dispatchEvent(new Event('input'));document.getElementById('session-seed').value=15}""",d)
 p.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
 return p
def bench(b,v,d,i):
 src=get(v).replace('window.V06={','window.V06={renderer,')
 p=session(b,src,d)
 p.evaluate("""()=>{
 const run=window.probe={load:performance.getEntriesByType("navigation")[0].loadEventEnd,paint:performance.getEntriesByType("paint").map(e=>e.startTime),frames:[],events:[],gpu:null};
 const now=()=>performance.now(),log=(k,...data)=>run.events.push([k,now(),...data]);
 const gl=V06.renderer.getContext();run.gpu=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL);
 const meter=(obj,k,tag)=>{const orig=obj[k];obj[k]=function(...args){const t=now();const r=orig.apply(this,args);let ms=now()-t;if(ms>.5)log(tag,ms);return r}};
 meter(V06.humanBodies.player.body.constructor.prototype,'computeBoundingSphere','bounds');
 for(let key of ['getProgramParameter','getUniformLocation','getActiveUniform','useProgram','drawElements','bufferData','compileShader','linkProgram','texImage2D'])meter(gl,key,key);
 meter(V06.renderer,'render','render');
 const tick=V06.tick;
 V06.tick=function(t){const a=now();tick.call(this,t);const end=now();if(!run.click)return;const s=V06.snapshot;run.frames.push([t,a,end,s.sim,s.accumulator,s.locked,s.owner,s.phase])};
 document.addEventListener('click',e=>{if(e.target.id==='startBtn')run.click=now()},true);
 document.addEventListener('pointerlockchange',()=>log('lock',!!document.pointerLockElement));
 document.addEventListener('keydown',e=>log('input',e.code),true);
 }""")
 p.click('#startBtn');p.keyboard.press('r')
 p.wait_for_function("V06.snapshot.owner==='player'||V06.snapshot.sim>4200")
 data=p.evaluate("({...probe,tasks,trace:V06.trace})");p.close()
 (out/f'{v}-{d}-{i}.json').write_text(json.dumps(data))
 f=data['frames'];ev=data['events'];start=data['click']
 print(v,d,i,'first',round(f[0][2]-start,1),'max',round(max(y[0]-x[0] for x,y in zip(f,f[1:])),1),'top',[(e[0],round(e[2],1)) for e in ev if e[0] not in ['input','lock'] and e[2]>5][:10],flush=True)
if __name__=='__main__':
 with sync_playwright() as api:
  for i in range(int(sys.argv[1])):
   for d in [8,16]:
    order=['old','rc1','rc2'];j=(i+int(d==16))%3
    for v in order[j:]+order[:j]:
     b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
     bench(b,v,d,i)
     b.close()