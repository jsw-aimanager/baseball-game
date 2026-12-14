from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys,math
out=Path('matchlogs');out.mkdir(exist_ok=True)
def run(b,v,model,d,rep,base=True):
 key=f'{v}-{model}-{d}-{rep}';f=Path({'main':'shipped083/release/0.8.3/캐치볼-0.8.3.html','hot':'hot/release/0.8.3/캐치볼-0.8.3.html','game':'hot/game/캐치볼-0.8.3.html','vis':'vis/release/0.8.3/캐치볼-0.8.3.html'}[v])
 p=b.new_page(viewport={'width':1280,'height':720});p.set_default_timeout(35000)
 p.on('pageerror',lambda e:print('ERR',str(e)[:130],flush=True));p.goto(f.resolve().as_uri());p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',str(d));p.fill('#session-seed','15')
 defaults=p.evaluate("""()=>Object.fromEntries([...document.querySelectorAll('input[id^=control-],input[id^=pitch-]')].map(x=>[x.id,x.value]))""")
 p.evaluate("""([model,base,v])=>{let id=k=>document.getElementById(k);
 id('aero-model').value=model;if(!base)return;
 for(let who of ['player','partner']){
 id('pitch-'+who+'-rpm').value=1500;id('control-'+who+'-gain').value=2;
 for(let k of ['rightCm','upCm','radiusCm'])id('control-'+who+'-'+k).value=0;
 }
 id('pitch-player-speed').value=64;id('pitch-partner-speed').value=v==='main'?100:82;
 }""",[model,base,v]);p.click('#cfgBack')
 p.evaluate("""()=>{window.fr=[];window.rd=[];let tick=V06.tick;V06.tick=function(t){
 let a=performance.now();tick.call(this,t);let s=this.snapshot;
 if(s.sim>0)fr.push([t,performance.now(),s.sim,s.accumulator,s.owner,s.phase,...s.p,V06.stats083.steps,V06.stats083.hits]);
 let n=V06.trace.filter(e=>e.type==='release').length;if(n>rd.length)rd.push(document.querySelector('#pitch-readouts').innerText)
 }}""")
 p.click('#startBtn');p.keyboard.press('r')
 p.wait_for_function("V06.trace.some(e=>e.type==='release')");p.wait_for_function("V06.snapshot.owner==='player'||V06.snapshot.sim-V06.trace.find(e=>e.type==='release').t>1100")
 if p.evaluate("V06.snapshot.owner==='player'"):
  p.wait_for_timeout(350);p.mouse.down();p.wait_for_timeout(1070);p.mouse.up()
  p.wait_for_function("V06.trace.filter(e=>e.type==='release').length>=2")
  p.wait_for_function("V06.snapshot.owner==='partner'||V06.snapshot.sim-V06.trace.filter(e=>e.type==='release')[1].t>1450")
 if rep=='0':p.screenshot(path=out/(key+'.png'))
 data=p.evaluate("""()=>({fr,rd,trace:V06.trace,gpu:(g=>g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL))(document.querySelector('#legacy3d').getContext('webgl2'))})""");data['defaults']=defaults
 p.close();(out/(key+'.json')).write_text(json.dumps(data,ensure_ascii=False),encoding='utf8');report(key,data)
def report(key,data):
 f=data['fr'];ev=data['trace']; print(key,data['rd'][-1].replace('\n',' '),flush=True)
 for e in [e for e in ev if e['type']=='release']:
  start=e['t'];end=next((x['t'] for x in ev if x['type']=='pocket-contact' and x['t']>start),min(start+1000,f[-1][2]))
  i=next(i for i,r in enumerate(f) if r[2]>=start);j=next(i for i,r in enumerate(f) if r[2]>=end)
  gaps=sorted(f[k][0]-f[k-1][0] for k in range(i,j+1));print(e['side'],[round(gaps[math.ceil(len(gaps)*q)-1],1) for q in [.95,.99,1]],round(f[j][1]-f[i][1]),end-start,round(max(r[3] for r in f[i:j+1])*1000),f[j][9:],f[j][4],flush=True)
if __name__=='__main__':
 with sync_playwright() as api:
  b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
  for arg in sys.argv[1:]:
   v,m,d,i=arg.split(':');run(b,v,m,d,i,i!='default')
  b.close()