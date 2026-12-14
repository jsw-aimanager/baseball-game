from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path('matchlogs')
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 p=b.new_page();files=['shipped083/release/0.8.3/캐치볼-0.8.3.html','hot/game/캐치볼-0.8.3.html']
 data=[]
 for path in files:
  p.goto(Path(path).resolve().as_uri());p.wait_for_function('!!window.V06')
  data.append(p.evaluate("""()=>{let P=V06.physics,a=[];
   for(let m of ['A','separation','recovery','first-hit'])for(let decay of [false,true])for(let w of [[-154,17,12],[0,0,0],[250,-70,20]]){
    let p={angularVelocity:w,wind:[2,0,.3],seamOn:true,drag:.34,seam:.07,aeroModel:m,spinDecay:decay,sswMode:m==='A'?'legacy':m};
    let s={q:[0,0,0,1],v:[.5,1,-25],p:[0,1,0],t:0,distance:0};
    for(let i=1;i<=120;i++){s=P.flightStep(s,.002,p);if(s.w)p.angularVelocity=s.w;if(i%20===0)a.push(s)}
   }return a}"""))
 assert data[0]==data[1]
 p.evaluate("""()=>{localStorage.setItem('catch08.control.2',JSON.stringify({'pitch-partner-speed':'87','control-partner-upCm':'0','control-partner-radiusCm':'0','control-partner-axis':'23'}))}""");p.reload();p.wait_for_function('!!window.V06')
 state=p.evaluate("""()=>{let id=k=>document.getElementById(k),read=()=>['pitch-partner-speed','control-partner-upCm','control-partner-radiusCm','control-partner-axis'].map(k=>id(k).value);let a=read();id('reset-aim-partner').click();return [a,read()]}""")
 assert state==[['87','0','0','23'],['87','20','15','23']],state
 p.reload();p.wait_for_function('!!window.V06')
 assert p.evaluate("document.getElementById('control-partner-upCm').value")=='20'
 src=Path(files[1]).read_text('utf8').replace('window.V06={','window.V06={conditions,readSpin,')
 p.route('http://localhost:8162/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=src));p.goto('http://localhost:8162/');p.wait_for_function('!!window.V06')
 control=p.evaluate("""()=>{let result={};for(let side of ['player','partner'])for(let speed of [100,179,180])for(let gain of [0,1,2]){
 document.getElementById('pitch-'+side+'-speed').value=speed;document.getElementById('control-'+side+'-gain').value=gain;
 let a=Array.from({length:256},()=>V06.conditions(side,1).speed),w=Math.min(180-speed,5*(2-gain));
 if(Math.min(...a)<speed-w||Math.max(...a)>speed+w||w>0&&Math.max(...a)===Math.min(...a))throw Error('width');result[[side,speed,gain]]=[Math.min(...a),Math.max(...a)]}
 result.wind=[V06.readSpin([2,0,-10],[1,0,0],[2,0,0]),V06.readSpin([0,0,10],[-1,0,0]),V06.readSpin([0,0,-10],[0,0,0]),V06.readSpin([0,0,10],[0,0,1])];return result}""")
 print(state,control['wind'],len(data[0]),flush=True)
 (out/'verify.json').write_text(json.dumps(dict(physics=data,migration=state,control=control)))
 b.close()