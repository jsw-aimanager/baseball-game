"""Same simulation frame human/original partner A/B; then first-person input replay."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
import json,base64,hashlib,subprocess,os
ROOT=Path(__file__).resolve().parents[3];HTML=ROOT/'game/캐치볼-0.7.1.html';OUT=ROOT/'game/v071/evidence/skin-motion';OUT.mkdir(parents=True,exist_ok=True);source=HTML.read_text();api=(Path(__file__).parent/'fixed_adapter.js').read_text();modified=source.replace('tick(real){const now=clock(real);','tick(real){if(window.__fixed)return;const now=clock(real);');a,b=modified.rsplit('</script>',1);modified=a+api+'</script>'+b
with sync_playwright() as p:
 browser=p.chromium.launch(**browser_launch());pg=browser.new_page(viewport={'width':640,'height':480},offline=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(modified);pg.wait_for_function('!!V06');pg.click('#cfgBtn');pg.fill('#distanceNumber','8');pg.fill('#session-seed','15');pg.get_by_text('나와 파트너의 투구 변수',exact=True).click();pg.get_by_text('파트너의 투구',exact=True).click();pg.fill('#pitch-partner-rpm','1800');pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_timeout(1200);pg.evaluate('document.exitPointerLock()');pg.wait_for_function('V06.snapshot.sim>2400');pg.evaluate('__fixedStart()');pg.keyboard.press('g');pg.wait_for_function("V06.snapshot.actions.partner!=='preparing'",timeout=8000);data=[];firstOnly=os.getenv('CATCHBALL_FIRST_ONLY')=='1'
 if firstOnly:
  prior=json.loads((OUT/'skin-motion.json').read_text());assert prior['sha256']==hashlib.sha256(source.encode()).hexdigest();data=prior['partner_frames']
 from PIL import Image
 import io
 for i in range(0 if firstOnly else 75):
  r=pg.evaluate('ms=>__advance(ms,"partner")',32 if i%3==0 else 34);q=pg.evaluate('__advance(0,"partner-original")');assert r['sim']==q['sim'] and r['p']==q['p'] and r['grip']==q['grip'] and r['pocket']==q['pocket'];left=Image.open(io.BytesIO(base64.b64decode(r.pop('png').split(',')[1])));right=Image.open(io.BytesIO(base64.b64decode(q.pop('png').split(',')[1])));sheet=Image.new('RGB',(1280,480));sheet.paste(left,(0,0));sheet.paste(right,(640,0));sheet.save(OUT/f'{i:04d}.jpg',quality=88);data.append(r)
 if firstOnly:pg.evaluate('__advance(2500,"partner")')
 pg.evaluate('V06.partnerSkin.setEnabled(true)');pg.wait_for_timeout(50);frames=[]
 def frame(k):
  r=pg.evaluate('ms=>__advance(ms,"first")',32 if k%3==0 else 34);(OUT/f'first-{k:04d}.jpg').write_bytes(base64.b64decode(r.pop('png').split(',')[1]));frames.append(r)
 # Keys are real events; controller uses the fixed simulation clock.
 pg.keyboard.down('w')
 for k in range(30):frame(k)
 pg.keyboard.up('w')
 for k in range(30,45):frame(k)
 pg.keyboard.down('d')
 for k in range(45,75):frame(k)
 pg.keyboard.up('d')
 for k in range(75,90):frame(k)
 pg.keyboard.down('ArrowRight')
 for k in range(90,105):frame(k)
 pg.keyboard.up('ArrowRight');pg.keyboard.down('ArrowDown')
 for k in range(105,165):frame(k)
 pg.keyboard.up('ArrowDown');pg.keyboard.down('ArrowUp')
 for k in range(165,225):frame(k)
 pg.keyboard.up('ArrowUp')
 for k in range(225,240):frame(k)
 result={'sha256':hashlib.sha256(source.encode()).hexdigest(),'fixed_simulation_not_hardware_fps':True,'same_frame_ab':True,'partner_frames_reused':firstOnly,'partner_frames':data,'first_person_frames':frames,'errors':errors,'trace':pg.evaluate('V06.trace')};(OUT/'skin-motion.json').write_text(json.dumps(result,indent=2));assert not errors;browser.close()
for pattern,name in [('%04d.jpg','partner-ab-fixed.mp4'),('first-%04d.jpg','first-person-fixed.mp4')]:subprocess.run(['ffmpeg','-y','-framerate','30','-i',str(OUT/pattern),'-c:v','libx264','-pix_fmt','yuv420p','-crf','22',str(OUT/name)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
print('PASS same-frame A/B75 and first-person240; fixed simulation playback')
