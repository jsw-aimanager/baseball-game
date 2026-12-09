"""Unmodified HTML; fixed keyboard/mouse sequences, read-only state observations.
No predicted landing coordinate is used to steer view. Software renderer smoke.
"""
from pathlib import Path
import json,hashlib,platform,os
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
ROOT=Path(__file__).resolve().parents[3];HTML=Path(os.getenv('CB_TEST_HTML',str(ROOT/'game/캐치볼-0.7.2.html')));OUT=Path(os.getenv('CB_TEST_OUT',str(ROOT/'game/v072/evidence')));OUT.mkdir(parents=True,exist_ok=True);rows=[]
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch())
 for distance in (int(n) for n in os.getenv('CB_INPUT_DISTANCES','8,16,28').split(',')):
  pg=b.new_page(viewport={'width':640,'height':480});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));row={'distance':distance,'checks':{},'errors':errors}
  def check(k,v):row['checks'][k]=bool(v)
  def wait_sim(delta):
   at=pg.evaluate('V06.snapshot.sim');pg.wait_for_function('(x)=>V06.snapshot.sim>=x',arg=at+delta,timeout=60000)
  try:
   pg.set_content(HTML.read_text());pg.wait_for_function('!!window.V06');pg.click('#cfgBtn');pg.fill('#distanceNumber',str(distance));pg.fill('#session-seed','15');pg.click('#cfgBack');pg.click('#startBtn');pg.evaluate('document.exitPointerLock()');pg.mouse.move(320,240)
   pg.keyboard.press('Escape');before=pg.evaluate('V06.snapshot.sim');pg.wait_for_timeout(300);check('pause',pg.evaluate('V06.snapshot.sim')==before);pg.click('#resumeBtn');pg.evaluate('document.exitPointerLock()')
   pg.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='partner')",timeout=60000);check('automatic_without_G',True)
   wait_sim(1600);check('single_release',pg.evaluate("V06.trace.filter(e=>e.type==='release'&&e.side==='partner').length===1"))
   row['center_view_observed_catch']=pg.evaluate("V06.snapshot.owner==='player'")
   if distance==8:check('center_view_catch',row['center_view_observed_catch'])
   if row['center_view_observed_catch']:
    wait_sim(500);check('glove_hold',pg.evaluate("V06.snapshot.attachment==='glove'"));pg.keyboard.down('ArrowUp');pg.wait_for_timeout(70 if distance==8 else 150);pg.keyboard.up('ArrowUp');pg.mouse.down();pg.wait_for_timeout(600);pg.mouse.up();pg.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='player')",timeout=60000);check('transfer_once',pg.evaluate("V06.trace.filter(e=>e.type==='transfer'&&e.side==='player').length===1"));check('socket_release',pg.evaluate("V06.trace.filter(e=>e.type==='release').every(e=>e.socketError===0)"))
   pg.keyboard.press('w',delay=65);pg.keyboard.down('w');wait_sim(500);check('double_W_run',pg.evaluate('window.V072Run&&Math.hypot(V06.snapshot.feet.vx,V06.snapshot.feet.vz)>3'));pg.keyboard.up('w');wait_sim(1000);check('run_stop',pg.evaluate('!window.V072Run&&Math.hypot(V06.snapshot.feet.vx,V06.snapshot.feet.vz)<.03'))
   pg.keyboard.down('w');pg.keyboard.press('Escape');check('pause_resets_run',pg.evaluate('!window.V072Run'));pg.keyboard.up('w')
  except Exception as e:row['failure']=str(e)
  row['snapshot']=pg.evaluate('window.V06?.snapshot');row['trace']=pg.evaluate('window.V06?.trace');pg.screenshot(path=str(OUT/f'input-{distance}m.png'));rows.append(row);print(distance,row['checks'],row.get('failure',''),flush=True);pg.close()
 b.close()
report={'sha256':hashlib.sha256(HTML.read_bytes()).hexdigest(),'os':platform.platform(),'browser':b.version,'kind':'actual DOM/keyboard/mouse; automated, not human/120fps','rows':rows,'not_executed':['visual Shift catch is in screen072.py','human visual acceptance','target 120fps']};(OUT/'input072.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));assert all(not r.get('failure') and not r['errors'] and all(r['checks'].values()) for r in rows)
