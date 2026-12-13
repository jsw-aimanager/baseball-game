import os,json,math,csv,io
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
exe=os.environ.get('CHROMIUM_PATH') or next((d.parent/'ob-browser').rglob('chrome-headless-shell'),None)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(exe) if exe else None,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 pg=b.new_context(offline=True,viewport=dict(width=1320,height=1000),accept_downloads=True).new_page()
 errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto((d/'야구공-그립-스핀-비행-실험실.html').as_uri())
 pg.wait_for_function("typeof flightLab !== 'undefined'")
 pg.locator('#sswInspect').evaluate("e=>e.closest('details').open=true")
 assert pg.locator('#sswMode').input_value()=='separation' and pg.locator('#airSeam').is_disabled()
 pg.locator('#gripTwo').click()
 pg.locator('#fire').click()
 baseline=pg.evaluate('flightLab.report().current.end.p')
 pg.locator('#sswMode').select_option('legacy')
 assert not pg.locator('#airSeam').is_disabled()
 pg.locator('#fire').click()
 legacy=pg.evaluate('flightLab.report().current.end.p')
 assert math.dist(baseline,legacy)>.001
 def diagnostic():
  pg.locator('#sswInspect').click()
  text=pg.locator('#sswDescription').inner_text()
  assert '박리각' in text and '압력차' in text, text
  with pg.expect_download() as got:pg.locator('#sswExport').click()
  return json.loads(got.value.path().read_text(encoding='utf-8'))
 x=diagnostic()
 assert len(x['separation']['rows'])==24 and x['ends']['separation']['event']=='plane' and x['dtS']==.0005
 assert len(x['pairedDeltaMm']['separation'])==2
 assert pg.locator('#sswDescription svg polyline').count()==2
 pg.locator('#sswDescription').screenshot(path=str(d/'ssw-pressure-preview.png'))
 pg.locator('#sswMode').select_option('separation')
 pg.locator('#compareGrips').click()
 assert '포심 − 투심' in pg.locator('#gripCompare').inner_text()
 pg.locator('#auditSeam').click()
 assert '모든 비행 상태 일치' in pg.locator('#seamAudit').inner_text()
 pg.locator('#fire').click()
 with pg.expect_download() as got: pg.locator('#exportFlight').click()
 csvRows=list(csv.DictReader(io.StringIO(got.value.path().read_text())))
 assert any(row['ssw_mode']=='separation' for row in csvRows)
 pg.locator('#launchSpeed').fill('55');pg.locator('#launchPitch').fill('0')
 y=diagnostic()
 assert all(v['event']=='ground' for v in y['ends'].values()) and all(v is None for v in y['pairedDeltaMm'].values())
 pg.locator('#airHeight').fill('0'); z=diagnostic()
 assert z['ends']['separation']==z['ends']['off'] and z['separation']['force']==[0,0,0]
 assert not errors,errors
 out=dict(twoSeamNewEnd=baseline,twoSeamLegacyEnd=legacy,analyzed=x,slowGroundFirst=y['ends'],zeroHeightExact=True,csvRows=len(csvRows),errors=errors)
 (d/'ssw-ui-test.json').write_text(json.dumps(out,indent=2)+'\n')
 print(dict(deltaM=math.dist(baseline,legacy),rows=len(csvRows),slow=y['ends']['new'] if 'new' in y['ends'] else y['ends']['separation']))
