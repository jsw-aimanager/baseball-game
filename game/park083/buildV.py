from pathlib import Path
import base64,hashlib
s=Path('hot/game/캐치볼-0.8.3.html').read_text('utf8')
def patch(a,b):
 global s
 assert s.count(a)==1,(a[:70],s.count(a))
 s=s.replace(a,b)
def file(name):return Path(name).read_text('utf8-sig' if False else 'utf-8-sig')
def img(f):return 'data:image/jpeg;base64,'+base64.b64encode(Path('artHF/'+f).read_bytes()).decode()
sky=file('park.js').replace('SKYDATA',img('green_point_park.sky')).replace('SODDATA',img('grass_ground.jpg'))
s=s[:s.index('const turf = fieldTexture')]+sky+s[s.index('const player=makeRig'):]
patch('const cross=document.createElement',file('detail.js')+'\nconst cross=document.createElement')
patch("const fullBtn=document.createElement",file('live.js')+"\nconst fullBtn=document.createElement")
patch("last083=null;clearReleaseReadouts()","liveDay=null;last083=null;clearReleaseReadouts()")
patch('showReleaseReadout(data)}trace','showReleaseReadout(data);startDay(data)}trace')
patch("function catchBall(side,hand,kind){","function catchBall(side,hand,kind){endDay();")
patch(" for(const side of ['player','partner']){if(side===ball.lastThrower", """ if(liveDay&&!liveDay.ended){
  sampleDay();
  if(ball.phase==='rest'||ball.phase==='rolling'||(liveDay.side==='partner'?ball.p.z>player.root.position.z+.15:ball.p.z<partner.root.position.z-.15))endDay();
 }
 for(const side of ['player','partner']){if(side===ball.lastThrower""")
patch('hud083();','hud083();landscape();statsDay();if(modeDay.value==="off")cross.hidden=true;')
patch("+'|'+shadowMode.value;","+'|'+shadowMode.value+'|'+redrawDay;")
patch("renderer.setSize(w,h,false);","{renderer.domElement.style.width=w+'px';renderer.domElement.style.height=h+'px';renderer.setPixelRatio(Math.min(1.5,devicePixelRatio));renderer.setSize(w,h,false);}")
patch("0.8.3 HF1</title>","0.8.3 Park Preview</title>")
s=s.replace('0.8.3 HF1','0.8.3 PARK')
for folder in ['game','release/0.8.3']:
 p=Path('vis',folder,'캐치볼-0.8.3.html');p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(s.encode())
print(len(s.encode()),hashlib.sha256(s.encode()).hexdigest())