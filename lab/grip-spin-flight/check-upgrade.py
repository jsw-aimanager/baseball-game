"""Drive the integrated lab UI in offline Chromium, and read the actual exports."""
from pathlib import Path
import json, math, os
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
app=next(d.glob('야구공*.html'))
chrome=os.environ.get('CHROMIUM_PATH')
def vecdiff(x,y):return math.dist(x,y)
def read(page,j):return page.evaluate(j)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=chrome,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 ctx=b.new_context(viewport={'width':1350,'height':1050},accept_downloads=True)
 ctx.route('http**/*',lambda r:r.abort())
 page=ctx.new_page();err=[]
 page.on('pageerror',lambda e:err.append(str(e)))
 page.on('console',lambda m:err.append(str(m.text)) if m.type=='error' else None)
 page.goto(app.as_uri());page.wait_for_function('window.flightLab && window.gripLab && flightLab.field()')
 page.click('#fire');page.locator('#timeline').fill('0.24')
 page.locator('#fieldCanvas').scroll_into_view_if_needed()
 sender=read(page,'flightLab.paintField(); flightLab.field()')
 page.locator('#fieldCanvas').screenshot(path=d/'sending.png')
 page.click('#lookReceiver')
 receiver=read(page,'flightLab.paintField(); flightLab.field()')
 assert sender['side']=='thrower' and receiver['side']=='receiver'
 assert sender['t']==receiver['t'] and sender['p']==receiver['p'] and sender['q']==receiver['q']
 assert sender['viewVisible'] and receiver['viewVisible'],(sender,receiver)
 page.locator('#timeline').fill('0.65')
 page.locator('#fieldCanvas').scroll_into_view_if_needed()
 page.locator('#fieldCanvas').screenshot(path=d/'receiving.png')
 near=read(page,'flightLab.paintField(); flightLab.field()')
 assert near['pixels']>receiver['pixels']*2
 page.click('#realField');page.wait_for_function("flightLab.report().shown>.03")
 assert page.locator('#playSpeed').input_value()=='1'
 page.locator('#timeline').fill('0.24')
 page.locator('#auditSeam').locator('xpath=..').locator('summary').click()
 page.click('#auditSeam')
 audit=read(page,'flightLab.seamAudit()')
 assert audit['h0Exact'] and abs(audit['low'][0])>0.1 and vecdiff(audit['layout'],[0,0])>0.01 and vecdiff(audit['shape'],[0,0])>0.01
 grips={}
 for name in ['four','two','loose']:
  page.select_option('#preset',name)
  r=read(page,'gripLab.contactFit.read()')
  assert r['totalPenetrating']==0 and r['worst']['mm']>=0
  gaps=[r['groups'][i]['pad']['mm'] for i in ['Index','Middle']]
  assert all(0<=a<=.75 for a in gaps)
  grips[name]={'worstMm':r['worst']['mm'],'padGapMm':gaps}
 page.select_option('#preset','four')
 page.click('#contactMode',force=True) if page.locator('#contactMode').is_visible() else page.locator('#contactMode').locator('xpath=../..').locator('summary').click()
 page.check('#contactMode')
 page.select_option('#fingerShearDir','z')
 fitted=read(page,'flightLab.initial()')
 assert fitted['release']['active']==2 and vecdiff(fitted['w'],fitted['release']['preW'])>1
 assert vecdiff(fitted['state']['v'],fitted['release']['preV'])>.1
 assert vecdiff(fitted['state']['q'],read(page,'gripLab.read().ballQuaternionHand'))<1e-10
 page.click('#fire')
 assert read(page,'flightLab.report().current.arr[0].v')==fitted['state']['v']
 q=fitted['state']['q']
 page.locator('#middle').fill('45')
 blocked=read(page,'flightLab.initial()')
 assert blocked['release']['globalPenetration'] and blocked['release']['active']==0
 assert blocked['state']['v']==blocked['release']['preV']
 page.click('#reset')
 page.locator('#index').fill('0')
 saved=read(page,'flightLab.initial()')
 assert any(f['status']=='hover' for f in saved['release']['contacts'])
 page.click('#reset')
 assert vecdiff(q,read(page,'flightLab.initial().state.q'))<1e-10
 page.set_viewport_size({'width':390,'height':844});page.reload();page.wait_for_function('window.flightLab')
 assert read(page,'document.documentElement.scrollWidth')==390
 page.click('#lookReceiver');page.click('#realField');page.wait_for_function('!!flightLab.report().current')
 assert not err,err
 print(json.dumps({'cameraSamePQT':True,'senderPixels':sender['pixels'],'receiverPixelsAt024':receiver['pixels'],'receiverPixelsAt065':near['pixels'],
  'aero':{k:audit[k] for k in ['h0Exact','low','high','layout','shape']},'factoryGrips':grips,
  'contact':{'preRPM':math.hypot(*fitted['release']['preW'])*30/math.pi,'postRPM':fitted['release']['rpm'],'preAxis': [x/math.hypot(*fitted['release']['preW']) for x in fitted['release']['preW']], 'postAxis':fitted['axis'],'speedBeforeKmh':math.hypot(*fitted['release']['preV'])*3.6,'speedAfterKmh':math.hypot(*fitted['state']['v'])*3.6,'blockedCases':['penetration','hover']},'browserErrors':err},indent=2))
 b.close()
