from playwright.sync_api import sync_playwright
from pathlib import Path
import json, base64
from hashlib import sha256
root=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(accept_downloads=True,viewport={"width":1280,"height":900},offline=True)
 page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((root/'Catchball-Audio-Lab.html').as_uri())
 assert page.evaluate("catchAudioLab.info().state")== 'not created'
 page.locator('#master').evaluate("(el)=>{el.value='0';el.dispatchEvent(new Event('input'))}")
 for k in ['step','arm','wind','spin','normal','pop','edge','miss','compare','rally']:
  page.locator(f'button[data-k="{k}"]').click()
  page.wait_for_function("catchAudioLab.info().state === 'running'")
  assert page.locator('#export').is_enabled()
  assert page.evaluate("catchAudioLab.info().playing")
 page.locator('#stop').click();assert not page.evaluate("catchAudioLab.info().playing")
 page.locator('#master').evaluate("(el)=>{el.value='32';el.dispatchEvent(new Event('input'))}")
 page.locator('[data-k="compare"]').click()
 with page.expect_download() as q:page.locator('#export').click()
 q.value.save_as(root/'Catchball-Catch-AB.wav')
 result=page.evaluate('''()=>{
  const A=catchAudioLab, s=A.data(), db=x=>x?20*Math.log10(x):null;
  const types=['step','arm','wind','spin','normal','pop','edge','miss','compare','rally'];
  const windowPeak=(d,t1,t2)=>{const a=Math.ceil(t1*d.SR),b=Math.floor(t2*d.SR);let p=0;for(let i=a;i<b;i++)p=Math.max(p,Math.abs(d.L[i]),Math.abs(d.R[i]));return p};
  const timings=Object.fromEntries(['normal','pop','edge'].map(k=>{const d=A.make(k,s), i0=Math.round(d.notes[0].start*d.SR), n=.090*d.SR;let P=0,E=0,j=0,front=0,high=0;for(let i=i0+1;i<i0+n;i++){let v=Math.abs(d.L[i]);if(v>P){P=v;j=i}let e=v*v;E+=e;front+=(i-i0<.004*d.SR)*e;high+=(d.L[i]-d.L[i-1])**2}return[k,{peak:dB(P),peakMs:(j-i0)/48,earlyEnergyFraction:front/E,highFrequencyProxy:high/E}]}));
  const velocities=[20,40,70,105,130,170].map(speed=>{const a={...s,speed};return{speed,E:A.energy(a).E,peak:dB(A.measure(A.make('pop',a)).peak)}});
  const d=A.make('compare',{...s,matched:true}), matches=d.notes.map(x=>dB(windowPeak(d,x.start,x.start+.30)));
  const sweep=[];let max=-Infinity;
  for(let i=0;i<45;i++){let x={...s,speed:20+(i*47)%151,rpm:(i*157)%3601,angle:(i*17)%76,retreat:(i%10)/2,arm:2+(i*7)%27,step:1+(i*29)%100,wind:true,spin:true,ending:['pop','normal','edge','miss'][i%4]};let m=A.measure(A.make('rally',x));sweep.push(m);max=Math.max(max,dB(m.peak)||-Infinity)}
  let z=A.make('spin',{...s,rpm:0}), a=A.make('pop',s), b=A.make('pop',{...s,rpm:0});
  const equal=(a,b)=>a.L.every((v,i)=>v===b.L[i]&&a.R[i]===b.R[i]);
  return {metrics:Object.fromEntries(types.map(k=>{let m=A.measure(A.make(k,s));return[k,{peak:dB(m.peak),rms:dB(m.rms)}]})),timings,velocities,matches,sweepMaxPeak:max,zeroSpin:A.measure(z).peak,noCatchOnMiss:A.make('rally',{...s,ending:'miss'}).notes.every(x=>x.E===undefined),rpmIndependentCatch:equal(a,b),deterministic:equal(A.make('rally',s),A.make('rally',s)), finiteSweep:sweep.every(m=>Number.isFinite(m.peak)&&Number.isFinite(m.rms))}
 }''')
 # actual buffers/outputs rather than synthetic mock
 assert result['zeroSpin']==0 and result['noCatchOnMiss'] and result['rpmIndependentCatch'] and result['deterministic'] and result['finiteSweep']
 assert result['sweepMaxPeak'] < -6
 assert abs(max(result['matches'])-min(result['matches']))<.0001
 assert all(a['peak']<b['peak'] for a,b in zip(result['velocities'],result['velocities'][1:]))
 assert result['timings']['pop']['earlyEnergyFraction']>result['timings']['edge']['earlyEnergyFraction']
 page.screenshot(path=root/'desktop.png',full_page=True)
 for w in (320,390,768):
  page.set_viewport_size({'width':w,'height':850});assert page.evaluate('document.documentElement.scrollWidth')<=w
  assert page.locator('#stop').is_visible()
  page.locator('[data-k="pop"]').click();assert page.evaluate("catchAudioLab.info().playing")
  page.locator('#stop').click()
 page.set_viewport_size({'width':390,'height':850});page.screenshot(path=root/'mobile.png',full_page=True)
 assert not errors, errors
 result.update({'browser':b.version,'desktopControls':10,'mobileCssWidths':[320,390,768],'errors':errors})
 (root/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
 print(json.dumps(result,ensure_ascii=False,indent=2))
