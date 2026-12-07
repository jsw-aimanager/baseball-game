from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib
R=Path(__file__).resolve().parents[3];H=R/'game/캐치볼-0.6.html';E=R/'game/v06/evidence/view-review';E.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 rows=[]
 for distance in [8,16]:
  pg=b.new_page(viewport={'width':960,'height':640},offline=True);pg.set_content(H.read_text());pg.wait_for_function('!!window.V06');pg.click('#cfgBtn');pg.fill('#distanceNumber',str(distance));pg.click('#cfgBack');pg.click('#startBtn');pg.wait_for_function('V06.snapshot.locked');pg.screenshot(path=str(E/f'neutral-{distance}m-start.png'));rows.append({'distance':distance,'event':'start','state':pg.evaluate('V06.snapshot')});pg.keyboard.press('Escape');pg.click('#resumeBtn');pg.wait_for_function('V06.snapshot.locked');pg.screenshot(path=str(E/f'neutral-{distance}m-resume.png'));rows.append({'distance':distance,'event':'resume','state':pg.evaluate('V06.snapshot')});pg.close()
 b.close()
(E/'neutral.json').write_text(json.dumps({'html_sha256':hashlib.sha256(H.read_bytes()).hexdigest(),'samples':rows},indent=2));assert all(x['state']['view']['yaw']==0 and x['state']['view']['pitch']==0 for x in rows)
