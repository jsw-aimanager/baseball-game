from browser_setup import browser_launch
from pathlib import Path
from playwright.sync_api import sync_playwright
import re,json,hashlib,math
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v072/evidence';scripts={}
for n in ['캐치볼-0.5-손소켓수정.html','캐치볼-0.7.2.html']:
 scripts[n]=re.findall(r'<script(?:[^>]*)>(.*?)</script>',(ROOT/'game'/n).read_text(),re.S)
result={'physics_source_identical':scripts['캐치볼-0.5-손소켓수정.html'][1]==scripts['캐치볼-0.7.2.html'][1],'scan_data_identical':scripts['캐치볼-0.5-손소켓수정.html'][0]==scripts['캐치볼-0.7.2.html'][0]}
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch());states=[]
 for n in scripts:
  pg=b.new_page();pg.add_script_tag(content=scripts[n][0]);pg.add_script_tag(content=scripts[n][1]);states.append(pg.evaluate('''()=>{const p={speed:64.8,rpm:1080,axis:7,gyro:10,phase:180,preset:'four',seamOn:true,seam:.07,drag:.34,wind:[.2,0,-.1],ground:false};const run=(params)=>{let s={t:0,distance:0,p:[0,1.85,0],v:[0,2,-18],q:BallPhysics.initial(params)};for(let i=0;i<400;i++)s=BallPhysics.step(s,.002,params);return s};return {on:run(p),off:run({...p,seam:0}),phase:run({...p,phase:73}),axis:run({...p,axis:90})}}'''));pg.close()
 result['baseline_max_abs_difference']=max(abs(a-b) for key in ['p','v','q'] for a,b in zip(states[0]['on'][key],states[1]['on'][key]));result['seam_on_vs_development_zero_m']=math.dist(states[1]['on']['p'],states[1]['off']['p']);result['phase_delta_m']=math.dist(states[1]['on']['p'],states[1]['phase']['p']);result['axis_delta_m']=math.dist(states[1]['on']['p'],states[1]['axis']['p']);result['flight_states']=states
 pg=b.new_page();pg.add_script_tag(content=(ROOT/'game/v072/contact.js').read_text());result['contact']=pg.evaluate('''()=>{const cases=[];for(const n of [[0,1,0],[1,0,0],[0,-1,0]])for(const w of [[100,0,0],[-100,0,0],[0,100,0],[0,0,0]]){const v=n[1]?[5,-12*n[1],3]:[-15,2,3],e=SphereContact.energy(v,w),r=SphereContact.hit(v,w,n);cases.push({n,w,energyBefore:e,energyAfter:r.energy,v:r.v,omega:r.w})}let r={v:[1,0,2],w:[50,30,20]};for(let i=0;i<10000&&r.phase!=='rest';i++)r=SphereContact.roll(r.v,r.w,.002);return {cases,rest:r}}''');b.close()
profiles={'60Hz':[1/60]*60,'120Hz':[1/120]*120,'144Hz':[1/144]*144,'jitter':[.003,.031,.007,.059]*10};steps={}
for n,frames in profiles.items():
 if n=='jitter':frames=frames*1
 acc=0;t=0
 for dt in frames:
  acc+=dt
  while acc+1e-10>=.002:acc-=.002;t+=1
 steps[n]={'ticks':t,'remainder':acc,'elapsed':sum(frames)}
result['accumulator_algorithm_only']=steps
(OUT/'physics.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k not in ['flight_states','contact']},indent=2))
assert result['physics_source_identical'] and result['baseline_max_abs_difference']==0
assert result['seam_on_vs_development_zero_m']>0 and result['phase_delta_m']>0
assert all(c['energyAfter']<=c['energyBefore']+1e-9 for c in result['contact']['cases'])
assert result['contact']['rest']['w']==[0,0,0]
