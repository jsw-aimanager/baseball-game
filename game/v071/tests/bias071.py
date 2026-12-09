from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
import argparse,json,math,hashlib,statistics
p=argparse.ArgumentParser();p.add_argument('--html',type=Path);p.add_argument('--seeds',default='15,16,17');args=p.parse_args();ROOT=Path(__file__).resolve().parents[3];HTML=args.html or ROOT/'game/캐치볼-0.7.1.html';OUT=ROOT/'game/v071/evidence';OUT.mkdir(exist_ok=True)
s=HTML.read_text();needle='ball.p.fromArray(state.p);ball.v.fromArray(state.v);ball.q=state.q;';assert s.count(needle)==1;s=s.replace(needle,needle+"window.__biasSamples?.push({t:sim,p:arr(ball.p)});").replace('if(distance<radius&&legal','if(false&&distance<radius&&legal').replace('renderer.shadowMap.enabled=true','renderer.shadowMap.enabled=false').replace('renderer.setSize(innerWidth,innerHeight,false)','renderer.setSize(320,240,false)');rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch())
 for distance in [8,16]:
  for seed in map(int,args.seeds.split(',')):
   pg=b.new_page(viewport={'width':640,'height':480},offline=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(s);pg.wait_for_function('!!V06');pg.click('#cfgBtn');pg.fill('#distanceNumber',str(distance));pg.fill('#session-seed',str(seed));pg.get_by_text('나와 파트너의 투구 변수',exact=True).click();pg.get_by_text('나의 송구',exact=True).click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-partner-rpm','1800');pg.fill('#pitch-player-rpm','2000');pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_timeout(1200);pg.evaluate('document.exitPointerLock()');pg.wait_for_function('V06.snapshot.sim>2300');pg.evaluate('window.__biasSamples=[]')
   for _ in range(6):
    pg.keyboard.press('g');pg.wait_for_timeout(180)
    if pg.evaluate("V06.trace.some(e=>e.type==='prepare')"):break
   pg.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='partner')");target=pg.evaluate('V06.player.bones.chest.getWorldPosition(V06.camera.position.clone()).toArray()');pg.wait_for_function('(z)=>__biasSamples.some(s=>s.p[2]>=z)',arg=target[2],timeout=8000);data=pg.evaluate('__biasSamples');cross=None
   for a,c in zip(data,data[1:]):
    if a['p'][2]<target[2]<=c['p'][2]:
     u=(target[2]-a['p'][2])/(c['p'][2]-a['p'][2]);cross=[a['p'][k]+u*(c['p'][k]-a['p'][k]) for k in range(3)];break
   row={'distance':distance,'seed':seed,'target':target,'cross':cross,'error_cm':[100*(cross[0]-target[0]),100*(cross[1]-target[1])],'release':pg.evaluate("V06.trace.find(e=>e.type==='release'&&e.side==='partner')"),'ground_before_plane':pg.evaluate("V06.trace.some(e=>e.type==='ground')"),'errors':errors};rows.append(row);print(distance,seed,row['error_cm'],flush=True);pg.close()
 b.close()
summary=[]
for distance in [8,16]:
 r=[x for x in rows if x['distance']==distance];summary.append({'distance':distance,'n':len(r),'mean_error_cm':[statistics.mean(x['error_cm'][i] for x in r) for i in [0,1]],'sd_cm':[statistics.stdev(x['error_cm'][i] for x in r) if len(r)>1 else None for i in [0,1]]})
result={'html':str(HTML),'sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'scope':'unintercepted fixed-seed actual throws; contact disabled only in memory; no flight state assigned','rows':rows,'summary':summary};(OUT/('bias-'+HTML.stem+'.json')).write_text(json.dumps(result,indent=2));print(summary)
