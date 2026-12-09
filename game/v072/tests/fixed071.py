"""Fixed SIMULATION-time playback: original JS 2ms solver, real input events.
No realtime/hardware-fps claim. Only test copy exposes clock/step/render adapters.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
import json,base64,hashlib,subprocess,os
ROOT=Path(__file__).resolve().parents[3];HTML=ROOT/'game/캐치볼-0.7.2.html';OUT=ROOT/'game/v072/evidence/fixed';OUT.mkdir(parents=True,exist_ok=True);source=HTML.read_text()
api=(Path(__file__).parent/'fixed_adapter.js').read_text()
modified=source.replace('tick(real){const now=clock(real);','tick(real){if(window.__fixed)return;const now=clock(real);');a,b=modified.rsplit('</script>',1);modified=a+api+'</script>'+b
rows=[]
with sync_playwright() as p:
 browser=p.chromium.launch(**browser_launch())
 for mode in os.getenv('CATCHBALL_FIXED_MODES','weak,strong,full,low-short,partner-field').split(','):
  pg=browser.new_page(viewport={'width':640,'height':480},offline=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(modified);pg.wait_for_function('!!V06');pg.click('#cfgBtn');pg.fill('#distanceNumber','8');pg.fill('#session-seed','15');pg.get_by_text('나와 파트너의 투구 변수',exact=True).click();pg.get_by_text('나의 송구',exact=True).click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-player-rpm','2000');pg.fill('#pitch-partner-rpm','1800');pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_timeout(1200);pg.evaluate('document.exitPointerLock()');pg.wait_for_function('V06.snapshot.sim>2400');pg.keyboard.press('g');pg.wait_for_function("V06.snapshot.owner==='player'",timeout=10000);pg.evaluate('__fixedStart()');frames=OUT/mode;frames.mkdir(exist_ok=True);data=[];count=0;elapsed=0
  def frame(ms,view=None):
   view=view or ('partner' if mode=='partner-field' else 'side')
   global count,elapsed
   r=pg.evaluate('([ms,view])=>__advance(ms,view)',[ms,view]);(frames/f'{count:04d}.jpg').write_bytes(base64.b64decode(r.pop('png').split(',')[1]));data.append(r);count+=1;elapsed+=ms
  def advance(n,view=None):
   for _ in range(n):frame(34 if count%3 else 32,view)
  advance(15)
  if mode=='low-short':pg.keyboard.down('c');advance(24)
  if mode=='full':pg.mouse.down(button='right')
  pg.mouse.down()
  if mode=='strong':advance(20)
  else:pg.evaluate('__advance(6)')
  pg.mouse.up();pg.wait_for_function("V06.snapshot.actions.player!=='preparing'",timeout=8000);advance(150 if mode=='partner-field' else 65)
  if mode=='full':pg.mouse.up(button='right')
  trace=pg.evaluate('V06.trace');row={'mode':mode,'sha256':hashlib.sha256(source.encode()).hexdigest(),'fixed_simulation_not_hardware_video':True,'nominal_fps':30,'frames':data,'trace':trace,'errors':errors};rows.append(row);(OUT/f'{mode}.json').write_text(json.dumps(row,indent=2));pg.close();subprocess.run(['ffmpeg','-y','-framerate','30','-i',str(frames/'%04d.jpg'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','22',str(OUT/f'{mode}.mp4')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);print(mode,'frames',len(data),'errors',errors,flush=True);assert not errors and len([e for e in trace if e['type']=='release' and e['side']=='player'])==1
 browser.close()
(OUT/'summary.json').write_text(json.dumps([{'mode':r['mode'],'frames':len(r['frames']),'sha256':r['sha256'],'errors':r['errors']} for r in rows],indent=2))
