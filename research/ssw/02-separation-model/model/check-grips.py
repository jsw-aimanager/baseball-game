from pathlib import Path
import os,math,json
from playwright.sync_api import sync_playwright
d=Path(__file__).parent.resolve()
exe=os.environ.get('CHROMIUM_PATH') or next((d.parent/'ob-browser').rglob('chrome-headless-shell'),None)
def qdist(a,b):
 return min(math.dist(a,b),math.dist(a,[-v for v in b]))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(exe) if exe else None,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 pg=b.new_context(offline=True,viewport={'width':1300,'height':1000}).new_page();err=[]
 pg.on('pageerror',lambda e:err.append(str(e)))
 pg.goto((d/'야구공-그립-스핀-비행-실험실.html').as_uri())
 pg.wait_for_function("()=>!!window.gripLab")
 info=lambda:pg.evaluate('gripLab.read()')
 fit=lambda:pg.evaluate("()=>{const f=gripLab.contactFit.read();return [f.totalPenetrating, f.groups.Index.pad.mm, f.groups.Middle.pad.mm]}")
 first=info()
 assert first['preset']=='four'
 assert pg.locator('#gripFour').get_attribute('aria-pressed')=='true'
 assert not pg.locator('#yaw').is_visible() and not pg.locator('#preset').is_visible()
 assert fit()[0]==0
 pg.locator('#gripTwo').click();two=info();twofit=fit()
 assert two['preset']=='two' and twofit[0]==0 and max(twofit[1:])<.25
 assert two['controls']['index']!=first['controls']['index'] and qdist(two['ballQuaternionHand'],first['ballQuaternionHand'])>.1
 assert pg.locator('#gripTwo').get_attribute('aria-pressed')=='true'
 pg.locator('#scene').scroll_into_view_if_needed()
 pg.wait_for_timeout(350)
 assert pg.locator('#dragBall').get_attribute('aria-pressed')=='false'
 x,y=pg.evaluate("gripLab.ballScreenPosition()")
 pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+42,y+22,steps=8);pg.mouse.up()
 edited=info()
 assert qdist(edited['ballQuaternionHand'],two['ballQuaternionHand'])>.1
 assert edited['ballCenterHandM']==two['ballCenterHandM']
 assert all(edited['controls'][k]==two['controls'][k] for k in ('index','middle','thumb'))
 assert '조정됨' in pg.locator('#gripPresetLabel').inner_text()
 pg.locator('#gripTwo').click();assert info()==two
 pg.locator('#gripFour').click();assert info()==first
 pg.locator('#scene').scroll_into_view_if_needed()
 box=pg.locator('#scene canvas').bounding_box();x,y=box['x']+35,box['y']+40
 old_screen=pg.evaluate("gripLab.ballScreenPosition()")
 pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+45,y+28,steps=6);pg.mouse.up()
 assert info()==first and math.dist(old_screen,pg.evaluate("gripLab.ballScreenPosition()"))>1
 pg.locator('#gripFineAngles summary').click();assert pg.locator('#yaw').is_visible()
 pg.locator('#fire').click()
 assert pg.evaluate('flightLab.report().current.event')=='plane'
 assert qdist(pg.evaluate('flightLab.report().current.arr[0].q'),first['ballQuaternionHand'])<1e-8
 # Legacy hand/camera switching must not disable the selected grip.
 assert pg.evaluate("typeof cfdLab.status")== 'function'
 assert not err,err
 result={'default':first['preset'],'two':two['preset'],'twoMesh':twofit,'dragQuaternionDelta':qdist(edited['ballQuaternionHand'],two['ballQuaternionHand']),'reset':True,'orbitGripUnchanged':True,'flight':True,'pageErrors':err}
 print(json.dumps(result));(d/'grip-ui-check.json').write_text(json.dumps(result,indent=2))
