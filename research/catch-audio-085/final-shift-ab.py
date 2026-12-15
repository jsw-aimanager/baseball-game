from pathlib import Path
import json,tempfile,sys
from playwright.sync_api import sync_playwright
probe="""window.replayAero=({d,v,repeat})=>{
document.querySelector('#distanceNumber').value=d;document.querySelector('#session-seed').value=15;aeroModelSelect.value='recovery';
for(const who of ['partner','player'])for(const [group,key,val] of [['pitch','speed',v],['pitch','rpm',1500],['pitch','axis',0],['pitch','gyro',90],['control','gain',2],['control','radiusCm',0],['control','rightCm',0],['control','upCm',0]])document.getElementById(group+'-'+who+'-'+key).value=val;
start();readyAt=Infinity;let sent=false,keys=[],traceFrom=trace.length;
for(let n=0;n<1500;n++){if(n===20)prepareThrow('partner',1);step(.002);
if(!sent&&ball.phase==='flight'&&!ball.owner){if(repeat)cameraYaw+=Math.PI;for(let i=0;i<2;i++){let t=performance.now();V06.shiftKey({code:'ShiftLeft',repeat:false,timeStamp:t},true);V06.shiftKey({code:'ShiftLeft'},false);keys.push(performance.now()-t)}sent=true}
if(sent&&trace.slice(traceFrom).some(e=>['catch','ground','edge'].includes(e.type)))break}
return {d,v,repeat,keys,stats:{...stats083},events:trace.slice(traceFrom).filter(e=>['parry','parry-blocked','release','local-preflight','catch','ground','edge'].includes(e.type)).map(e=>[e.type,e.t,e.side||'',e.reason||'',e.accepted??null])}
};"""
out=[]
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(Path(sys.argv[3]).resolve()),args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 for f in sys.argv[1:3]:
  target=Path(tmp)/'replay.html';target.write_text(Path(f).read_text().replace('window.V06={stats083',probe+'window.V06={stats083'))
  p=b.new_page();p.goto(target.as_uri());p.wait_for_function('!!window.V06');p.evaluate('V06.tick=()=>{}')
  rows=[]
  for d,v in [(8,82),(16,100),(30,145)]:
   for repeat in range(2):rows.append(p.evaluate('c=>replayAero(c)',dict(d=d,v=v,repeat=repeat)))
  out.append(rows);p.close()
 b.close()
Path(__file__).with_name('shift-ab.json').write_text(json.dumps(out))
print([(r['d'],r['events']) for r in out[1]])
assert all(a['events']==b['events'] for a,b in zip(*out))
