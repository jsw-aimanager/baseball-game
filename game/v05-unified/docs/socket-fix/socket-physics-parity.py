from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
files=['캐치볼-0.5-FPS시점수정.html','캐치볼-0.5-손소켓수정.html'];result={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 for name in files:
  page=b.new_page(offline=True);page.set_content(Path('/workspace/baseball-game/game',name).read_text());page.wait_for_function('window.Unified');data=page.evaluate('''()=>{let out=[];for(const distance of [8,16])for(const z of [-15,-5,0,4,5,9,30]){let p=pitchConditions(12345,0,false,false,{speed:100,rpm:1080,axis:7,gyro:10,phase:180,rx:-.28,ry:1.72,extension:1.25,drag:.34,seam:.07,distance});p={...p,targetZ:z,aimTarget:[0,1.4,z],aimOffset:[0,0]};const f=prepare(p);out.push({distance,z,params:f.p,arrival:Number.isFinite(f.arrival)?f.arrival:'free',dt:f.dt,xyz:Array.from(f.xyz),end:f.end})}return out}''');result[name]={'sha256':hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest(),'cases':len(data),'allFinite':all(all(isinstance(v,(int,float)) for v in a['xyz']) for a in data)};page.close()
 b.close()
assert result[files[0]]==result[files[1]],result
Path('/workspace/scratch/socket-physics-parity.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
