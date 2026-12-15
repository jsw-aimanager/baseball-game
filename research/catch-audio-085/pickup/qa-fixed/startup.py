from pathlib import Path
from playwright.sync_api import sync_playwright
import json
d=Path(__file__).resolve().parent
base=next(d.parent.glob('*Q-recovery.html'))
cand=next(d.glob('*Q-audio-pause.html'))
probe="""window.timing={contexts:[],clicks:[],resumes:[],alloc:[],buf:[],native:typeof Uint8Array.fromBase64==='function'};const B=AudioContext;window.AudioContext=class extends B{constructor(...a){const t=performance.now();super(...a);timing.contexts.push([t,performance.now()])}resume(){timing.resumes.push(performance.now());return super.resume()}createBuffer(...a){timing.alloc.push(performance.now());const b=super.createBuffer(...a);timing.buf.push(b);return b}};addEventListener('click',e=>{if(e.target.id==='startBtn')timing.clicks.push(performance.now())},true);"""
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(d.parents[1]/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 for i in range(4):
  for f in ([base,cand] if i%2==0 else [cand,base]):
   p=b.new_page(viewport={'width':320,'height':240},offline=True);p.add_init_script(probe);p.goto(f.as_uri());p.wait_for_function('!!window.V06')
   for j in range(2):
    p.click('#startBtn');p.wait_for_function('timing.resumes.length==='+str(j+1));p.keyboard.press('Escape');p.click('#exitBtn')
   row=p.evaluate("""async()=>({native:timing.native,ctx:timing.contexts[0][1]-timing.contexts[0][0],cold:timing.resumes[0]-timing.clicks[0],warm:timing.resumes[1]-timing.clicks[1],prep:timing.resumes[0]-timing.contexts[0][1],buffers:await Promise.all(timing.buf.map(async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b.getChannelData(0)))).map(x=>x.toString(16).padStart(2,'0')).join('')))})""")
   row.update(round=i,version='base' if f==base else 'candidate');rows.append(row);(d/'final-startup.json').write_text(json.dumps(rows));print(i,row['version'],row['cold'],row['warm'],row['prep'],flush=True);p.close()
 b.close()
