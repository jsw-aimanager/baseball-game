from pathlib import Path
from playwright.sync_api import sync_playwright
import json
d=Path(__file__).resolve().parent
base=next(d.parent.glob('*Q-recovery.html'))
src=base.read_text()
old=""" const raw=atob(encoded),clip=audio.createBuffer(1,raw.length/2,48000),dst=clip.getChannelData(0);
 for(let i=0;i<dst.length;i++){const word=raw.charCodeAt(2*i)|(raw.charCodeAt(2*i+1)<<8);dst[i]=(word<<16>>16)/32768}clips[kind]=clip;"""
new=""" if(typeof Uint8Array.fromBase64==='function'){
  const bytes=Uint8Array.fromBase64(encoded),view=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
  const clip=audio.createBuffer(1,bytes.length/2,48000),dst=clip.getChannelData(0);
  for(let i=0;i<dst.length;i++)dst[i]=view.getInt16(i*2,true)/32768;
  clips[kind]=clip;
 }else{
"""+old+"\n }"
assert src.count(old)==1
cand=d/'decode-trial.html';cand.write_text(src.replace(old,new))
probe="""window.timing={contexts:[],clicks:[],resumes:[],alloc:[],buf:[],native:typeof Uint8Array.fromBase64==='function'};const B=AudioContext;window.AudioContext=class extends B{constructor(...a){const t=performance.now();super(...a);timing.contexts.push([t,performance.now()])}resume(){timing.resumes.push(performance.now());return super.resume()}createBuffer(...a){timing.alloc.push(performance.now());const b=super.createBuffer(...a);timing.buf.push(b);return b}};addEventListener('click',e=>{if(e.target.id==='startBtn')timing.clicks.push(performance.now())},true);"""
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(d.parents[1]/'ob-browser/chrome-headless-shell-linux64/chrome-headless-shell'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 for i in range(6):
  for f in ([base,cand] if i%2==0 else [cand,base]):
   p=b.new_page(viewport={'width':320,'height':240},offline=True);p.add_init_script(probe);p.goto(f.as_uri());p.wait_for_function('!!window.V06')
   for j in range(2):
    p.click('#startBtn');p.wait_for_function('timing.resumes.length==='+str(j+1));p.keyboard.press('Escape');p.click('#exitBtn')
   row=p.evaluate("""async()=>({native:timing.native,ctx:timing.contexts[0][1]-timing.contexts[0][0],cold:timing.resumes[0]-timing.clicks[0],warm:timing.resumes[1]-timing.clicks[1],prep:timing.resumes[0]-timing.contexts[0][1],buffers:await Promise.all(timing.buf.map(async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b.getChannelData(0)))).map(x=>x.toString(16).padStart(2,'0')).join('')))})""")
   row.update(round=i,version='base' if f==base else 'candidate');rows.append(row);(d/'decode-ab.json').write_text(json.dumps(rows));print(i,row['version'],row['cold'],row['warm'],row['prep'],flush=True);p.close()
 b.close()
