"""Real lateral input before and after wind-up. Exercise partner control through the UI."""
from pathlib import Path
__file__=str(Path(__file__).resolve().parents[1]/'review01/crouch_target.py')
exec(Path(__file__).read_text().split('\nwith sync_playwright() as api:')[0])
source=source.replace('window.advanceTo=async ms=>{',"""window.untilExtract=async()=>{
 for(let i=0;i<3500;i++){
  if(pending.size){await new Promise(r=>setTimeout(r,10));continue}
  step(.002);
  if(actors.partner.action?.started)return arr(wp(humanBodies.player.chestAim));
 }
 throw Error('extraction missing')
};
window.walkTo=t=>{while(sim<t&&!pending.size)step(.002);return arr(wp(humanBodies.player.chestAim))};
window.advanceTo=async ms=>{""")
source=source.replace('target:arr(aimTarget),old:', 'root:arr(wp(player.root)),target:arr(aimTarget),old:')
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());rows=[]
 for mode in ['base','walk','xyz','full','stay']:
  p,err=local_page(b,source)
  p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','16');p.fill('#session-seed','15')
  p.get_by_text('제구 설정 · 나와 파트너',exact=True).click()
  p.get_by_text('파트너 제구',exact=True).click()
  if mode=='xyz':
   for k in 'xyz':p.fill('#control-partner-'+k,'2')
  if mode=='full':
   p.fill('#control-partner-gain','2');p.fill('#control-partner-yaw','5')
   p.locator('#control-partner-gain').scroll_into_view_if_needed()
   p.screenshot(path=str(args.output.with_suffix('.png')))
  p.select_option('#shadow-mode','off');p.click('#cfgBack');p.mouse.move(285,210)
  p.click('#startBtn');p.wait_for_function('V06.snapshot.locked')
  if mode in ('walk','stay'):p.keyboard.down('d')
  p.evaluate('walkTo(300)');p.keyboard.up('d')
  before=p.evaluate('untilExtract()')
  if mode=='walk':p.keyboard.down('a')
  p.evaluate('advanceTo(50)')
  rec=p.evaluate("""()=>({aim:partnerAims[0],after:walkTo(0),release:V06.trace.find(e=>e.type==='release')})""")
  rec.update(mode=mode,before=before)
  rows.append(rec);args.output.write_text(json.dumps(rows,indent=1))
  assert not err and rec['release']['socketError']==0
  p.close()
 a,w,x,g,stay=rows
 assert abs(w['aim']['target'][0]-a['aim']['target'][0])>.1
 assert w['aim']['target'][::2]==w['aim']['root'][::2]
 assert abs(w['after'][0]-w['before'][0])>.1
 assert w['aim']['target']==stay['aim']['target']
 assert all(stay['release'][k]==w['release'][k] for k in ['p','v','w','q'])
 assert x['release']['p']!=a['release']['p'] and x['release']['v']==a['release']['v']
 assert g['release']['params']['speed']==82 and g['release']['params']['rpm']==1500
 assert g['aim']['target']==a['aim']['target']==x['aim']['target']
 print('PASS')
