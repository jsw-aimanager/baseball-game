import csv, io, json, math, os
from pathlib import Path
from playwright.sync_api import sync_playwright
d=Path(__file__).resolve().parent
pagefile=next(d.glob('야구공*.html'))
chrome=os.environ.get('CHROMIUM_PATH') or next((d.parent/'ob-browser').rglob('chrome-headless-shell'),None)
errors=[]
def wire(page):
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
def qerr(a,b):
 return min(math.dist(a,b),math.dist(a,[-x for x in b]))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=str(chrome) if chrome else None,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 ctx=b.new_context(accept_downloads=True,viewport={'width':1320,'height':1050})
 ctx.route('https://**/*',lambda r:r.abort())
 pg=ctx.new_page();wire(pg);pg.goto(pagefile.as_uri());pg.wait_for_function('window.flightLab && window.gripLab')
 pg.locator('#spinScene').scroll_into_view_if_needed()
 pg.wait_for_timeout(650)
 pg.click('#fire')
 pg.click('#playFlight') if pg.locator('#playFlight').inner_text()=='일시정지' else None
 pg.locator('#timeline').fill('0')
 initial=pg.evaluate('flightLab.initial()')
 rpt=pg.evaluate('flightLab.report()')
 assert rpt['current']['event']==rpt['control']['event']=='plane'
 assert qerr(rpt['displayQ'],initial['state']['q'])<1e-7
 assert qerr(rpt['current']['arr'][0]['q'],pg.evaluate('gripLab.read().ballQuaternionHand'))<1e-12
 assert rpt['current']['arr'][0]==rpt['control']['arr'][0]
 pg.locator('#timeline').fill('0.02')
 trace=pg.evaluate("""()=>{const a=flightLab.report(),o=a.current.input;return {shown:a.shown,q:a.displayQ,expect:BallPhysics.advance(o.state.q,o.w,a.shown)}}""")
 assert qerr(trace['q'],trace['expect'])<1e-7
 pg.select_option('#shutter','240')
 pg.click('#pinFlight')
 pg.click('#phaseDial')
 phase=pg.evaluate('flightLab.initial()')
 assert phase['w']==initial['w'] and phase['state']['v']==initial['state']['v']
 assert qerr(phase['state']['q'],initial['state']['q'])>.12
 pg.click('#fire')
 second=pg.evaluate('flightLab.report()')
 assert second['current']['event']=='plane'
 assert abs(second['current']['end']['p'][2]-second['pinned']['end']['p'][2])<1e-7
 delta=math.dist(second['current']['end']['p'][:2],second['pinned']['end']['p'][:2])
 assert 0<delta<.1
 pg.locator('#timeline').fill('0.111')
 pg.select_option('#shutter','0')
 pg.locator('#flight').screenshot(path=str(d/'lab-check.png'))
 with pg.expect_download() as dl: pg.click('#exportFlight')
 rows=list(csv.DictReader(io.StringIO(Path(dl.value.path()).read_text())))
 assert len(rows)>900 and set(r['run'] for r in rows)=={'current','pinned','no_seam'}
 assert all(float(r['Fseam_x_N'])==0 for r in rows if r['run']=='no_seam')
 pg.locator('#scene canvas').scroll_into_view_if_needed();pg.click('#dragBall')
 start=pg.evaluate('gripLab.read().ballQuaternionHand')
 box=pg.locator('#scene canvas').bounding_box();x,y=box['x']+box['width']/2,box['y']+box['height']/2
 pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+50,y+28,steps=6);pg.mouse.up()
 after=pg.evaluate('gripLab.read().ballQuaternionHand');assert qerr(start,after)>.1
 pg.click('#saveA');pg.select_option('#preset','two');pg.click('#loadA');assert qerr(after,pg.evaluate('gripLab.read().ballQuaternionHand'))<1e-9
 pg.select_option('#axisFrame','ball')
 x=pg.evaluate('flightLab.initial()')
 pg.select_option('#preset','two')
 y=pg.evaluate('flightLab.initial()')
 assert math.dist(x['axis'],y['axis'])>.1
 pg.fill('#launchRPM','0');pg.fill('#launchPitch','-20');pg.click('#fire')
 ground=pg.evaluate('flightLab.report().current')
 assert ground['event']=='ground' and abs(ground['end']['p'][1]-.0366)<1e-7
 assert qerr(ground['end']['q'],ground['arr'][0]['q'])<1e-7
 core=pg.evaluate("""()=>{const o=flightLab.initial(), p={...o.air,seamOn:false,drag:0,angularVelocity:[0,0,0]};let s=o.state;for(let i=0;i<200;i++)s=BallPhysics.step(s,.002,p);return Math.abs(s.p[1]-(o.state.p[1]+.4*o.state.v[1]-.5*9.80665*.16))}""")
 assert core<1e-11
 checks=pg.evaluate('''()=>{
 const o=flightLab.initial(), axis=BallPhysics.unit(o.state.v), q=o.state.q, p={...o.air,wind:[0,0,0],angularVelocity:axis.map(x=>150*x)};
 const gyroN=BallPhysics.length(BallPhysics.forces(o.state.v,q,p).magnus);
 const out=[];
 for(const rpm of [90,1800,3600]){
   const w=[rpm*Math.PI/30,0,0], v=[0,2.42,-27.67];
   const base={...o, opts:{...o.opts,launchTgt:18},state:{...o.state,v}, w, air:{...o.air,angularVelocity:w}};
   const a=flightLab.run(base,false,.002), b=flightLab.run(base,false,.0005);
   const shifted={...base,state:{...base.state,q:BallPhysics.advance(q,w,15*Math.PI/180/BallPhysics.length(w))}};
   const c=flightLab.run(shifted);
   out.push({rpm, samePlane:a.event==='plane'&&b.event==='plane'&&c.event==='plane',integrationDiffMm:1000*Math.hypot(a.end.p[0]-b.end.p[0],a.end.p[1]-b.end.p[1]), phaseDiffMm:1000*Math.hypot(a.end.p[0]-c.end.p[0],a.end.p[1]-c.end.p[1])});
 }
 return {gyroN,out};
 }''')
 assert checks['gyroN']<1e-10
 assert all(row['samePlane'] and row['integrationDiffMm']<.1 for row in checks['out']),checks
 pg.set_viewport_size({'width':390,'height':844});pg.reload();pg.wait_for_function('window.flightLab')
 assert pg.evaluate('document.documentElement.scrollWidth')==390
 pg.click('#fire');pg.wait_for_function("flightLab.report().current?.event==='plane'")
 assert not errors,errors
 print(json.dumps({'browser':'Chromium, blocked HTTP(S)', 'phase15DeltaCm':delta*100,'phase15DeltaXYcm': [(second['current']['end']['p'][i]-second['pinned']['end']['p'][i])*100 for i in range(2)],'defaultWithVsWithoutCm': [(rpt['current']['end']['p'][i]-rpt['control']['end']['p'][i])*100 for i in range(2)],'flightSeconds':rpt['current']['end']['t'], 'csvDataRows':len(rows),'groundRadiusM':ground['end']['p'][1],'vacuumAnalyticErrorM':core,'controlledSweeps':checks,'pageErrors':errors},indent=2))
 b.close()
