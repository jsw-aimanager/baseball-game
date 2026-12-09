"""Same fixed-simulation keyboard sequence; 30fps playback, not wall-clock/hardware measurement."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
from PIL import Image,ImageDraw
import json,base64,io,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v072/evidence/gait';OUT.mkdir(parents=True,exist_ok=True);api=(Path(__file__).parent/'fixed_adapter.js').read_text();allrows=[]
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch())
 for version in ('0.7.1','0.7.2'):
  src=(ROOT/f'game/캐치볼-{version}.html').read_text();modified=src.replace('tick(real){const now=clock(real);','tick(real){if(window.__fixed)return;const now=clock(real);');a,z=modified.rsplit('</script>',1);extra="window.__measure=()=>({feet:Object.fromEntries(['L','R'].map(s=>[s,{p:arr(wp(player.bones[s+'foot'])),swing:footState.get(player)?.feet[s]?.swing}])),hips:arr(wp(player.bones.hips)),chest:arr(wp(player.bones.chest)),head:arr(wp(player.bones.head)),running:!!window.V072Run,velocity:feet(sim)});";pg=b.new_page(viewport={'width':384,'height':288});pg.set_content(a+api+extra+'</script>'+z);pg.wait_for_function('!!V06');pg.click('#startBtn');pg.evaluate('document.exitPointerLock()');pg.evaluate('__fixedStart()'); rows=[]
  for i in range(100):
   if i==15:pg.keyboard.down('w')
   if i==40:pg.keyboard.up('w')
   if i==43:pg.keyboard.down('w')
   if i==46:pg.keyboard.up('w')
   if i==49:pg.keyboard.down('w')
   if i==75:pg.keyboard.up('w')
   r=pg.evaluate('([ms,angle])=>__advance(ms,angle)',[32 if i%3==0 else 34,'side' if i<52 else 'rear']);image=Image.open(io.BytesIO(base64.b64decode(r.pop('png').split(',')[1])));ImageDraw.Draw(image).text((12,12),version+' fixed simulation 30fps',fill='white');image.save(OUT/f'{version}-{i:04d}.jpg');r['measure']=pg.evaluate('__measure()');rows.append(r)
  allrows.append({'version':version,'sha256':hashlib.sha256(src.encode()).hexdigest(),'frames':rows});pg.close();print(version,'captured',flush=True)
 b.close()
for i in range(100):
 images=[Image.open(OUT/f'{v}-{i:04d}.jpg') for v in ('0.7.1','0.7.2')];width,height=images[0].size;sheet=Image.new('RGB',(width*2,height));sheet.paste(images[0],(0,0));sheet.paste(images[1],(width,0));sheet.save(OUT/f'ab-{i:04d}.jpg')
subprocess.run(['ffmpeg','-y','-framerate','30','-i',str(OUT/'ab-%04d.jpg'),'-c:v','libx264','-pix_fmt','yuv420p',str(OUT/'gait-fixed-comparison.mp4')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
for r in allrows:
 drift=[]
 for a,b in zip(r['frames'],r['frames'][1:]):
  for s in ('L','R'):
   fa,fb=a['measure']['feet'][s],b['measure']['feet'][s]
   if not fa['swing'] and not fb['swing']:drift.append(sum((x-y)**2 for x,y in zip(fa['p'],fb['p']))**.5)
 r['max_planted_sample_drift_m']=max(drift,default=0)
(OUT/'gait.json').write_text(json.dumps(allrows,indent=2));print([(r['version'],r['max_planted_sample_drift_m']) for r in allrows])
