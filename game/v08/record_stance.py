"""Real-time VP8 capture of the original renderer. Snapshot reads are observational."""
from verify_pointer import *
import base64
out=args.output.parent
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 records={}
 for mode in os.environ.get('VIEWS','first side').split():
  p=b.new_page(viewport={'width':570,'height':420},offline=True)
  errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(args.candidate.resolve().as_uri());p.wait_for_function('!!window.V06')
  p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed','15')
  p.evaluate("""()=>{for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value=1500;
    document.querySelector('#pitch-partner-speed').value=60}""")
  p.select_option('#shadow-mode','off');p.click('#cfgBack')
  p.evaluate("""()=>{
   const stream=document.querySelector('#legacy3d').captureStream(30);
   const rec=window.rec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8'});
   const chunks=[];rec.ondataavailable=e=>chunks.push(e.data);
   window.movie=new Promise(resolve=>rec.onstop=()=>{const r=new FileReader();
   r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(new Blob(chunks))});
   window.framesSeen=[];rec.start();function stamp(){const s=V06.snapshot;
    framesSeen.push([performance.now(),s.sim,s.stance.low,s.stance.pocket,s.p,s.view.pitch]);
    if(rec.state==='recording')requestAnimationFrame(stamp)}stamp()
   }""")
  box=p.locator('#startBtn').bounding_box();x,y=[int(box[k]+box[w]/2) for k,w in [('x','width'),('y','height')]]
  p.mouse.move(285,210);p.click('#startBtn');p.wait_for_function('V06.snapshot.locked')
  p.evaluate('document.exitPointerLock()');p.wait_for_function('!V06.snapshot.locked')
  p.mouse.move(x,y+90)
  if mode=='side':p.keyboard.press('v')
  p.wait_for_function("V06.snapshot.actions.partner==='delivery'||V06.trace.some(e=>e.type==='release')",timeout=40000)
  p.keyboard.down('c')
  p.wait_for_function("V06.snapshot.owner==='player'||V06.trace.some(e=>e.type==='release'&&V06.snapshot.sim-e.t>1600)",timeout=40000)
  p.wait_for_timeout(550)
  p.keyboard.up('c')
  data=p.evaluate('()=>{rec.stop();return movie}')
  (out/(mode+'.webm')).write_bytes(base64.b64decode(data))
  records[mode]=p.evaluate("({frames:framesSeen,events:V06.trace.filter(e=>['release','pocket-contact','catch','edge','ground'].includes(e.type))})")
  print(mode,len(records[mode]['frames']),[e['type'] for e in records[mode]['events']],errors,flush=True)
  args.output.write_text(json.dumps(records,indent=1))
  p.close()
 b.close()
