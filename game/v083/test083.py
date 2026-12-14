from bench083 import *
def page(b,version):
 p=b.new_page(viewport=dict(width=960,height=540),offline=True)
 p.set_default_timeout(7000)
 p.on('pageerror',lambda e:print('ERROR',e,flush=True))
 p.goto(Path('game/'+('v08/catchball-0.8.1.html' if version==1 else '캐치볼-0.8.'+str(version)+'.html')).resolve().as_uri())
 p.wait_for_function('!!window.V06')
 return p
def prep(p,d=16,seed=15,other=''):
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',str(d));p.fill('#session-seed',str(seed))
 p.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500';"+other)
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.click('#startBtn');p.keyboard.press('r')
def save(name,x):
 (out/(name+'.json')).write_text(json.dumps(x,ensure_ascii=False),encoding='utf8')
def aero(b):
 rel=next(e for e in json.loads((out/'2-8-0.json').read_text())['trace'] if e['type']=='release')
 rows={}
 for ver in [1,2,3]:
  p=page(b,ver)
  rows[ver]=p.evaluate("""r=>{
  let B=V06.physics, res={};
  for(let mode of ['A','B','zero','reverse','noWind','noDrag','half','separation','first-hit','recovery']){
   if(!['A','B'].includes(mode)&&verDummy)continue;
   let w=mode==='zero'?[0,0,0]:mode==='reverse'?r.w.map(x=>-x):r.w;
   let params={...r.params,angularVelocity:w,wind:mode==='noWind'?[0,0,0]:r.params.wind,seamOn:mode!=='B',aeroModel:mode==='B'?'B':'A',sswMode:['separation','first-hit','recovery'].includes(mode)?mode:'legacy',drag:mode==='noDrag'?0:r.params.drag};
   let s={p:r.p,v:r.v,t:0,q:r.q,distance:0},dt=mode==='half'?.001:.002;
   let forces=B.forces(s.v,s.q,params);
   for(let i=0;i<Math.round(.32/dt);i++)s=(B.flightStep||B.step)(s,dt,params);
   res[mode]={forces,p:s.p,v:s.v};
  }return res}""".replace('verDummy',str(ver==1).lower()),rel)
  print(ver,rows[ver]['A']['p'],rows[ver]['B']['p'],flush=True);p.close()
 save('aero',dict(release=rel,rows=rows))
def inputs(b):
 for key,seed in [('e',15),('q',16),('Shift',15)]:
  p=page(b,3)
  prep(p,16,seed,("document.querySelector('#pitch-partner-speed').value=60;document.querySelector('#control-partner-rightCm').value=-13" if key=='Shift' else "document.querySelector('#pitch-partner-speed').value=40"))
  p.wait_for_function("V06.trace.some(e=>e.type==='release')")
  def advance(t):p.wait_for_function("t=>V06.snapshot.sim-V06.trace.find(e=>e.type==='release').t>=t",arg=t)
  if key=='Shift':
   advance(120);p.keyboard.down('c');advance(1140);p.keyboard.press(key);advance(1650);p.keyboard.up('c')
  else:
   p.keyboard.down('ArrowDown');advance(1350);p.keyboard.up('ArrowDown');advance(2300 if key=='e' else 3500)
   print('before',key,p.evaluate('[V06.snapshot.p,V06.snapshot.phase]'),flush=True)
   p.keyboard.press(key);p.wait_for_timeout(2100)
  s=p.evaluate('V06.snapshot');print(key,s['owner'],s['p'],s['phase'],flush=True)
  p.screenshot(path=out/(key+'.png'))
  if s['owner']=='player':
   if key!='Shift':
    p.keyboard.down('ArrowUp');p.wait_for_function('V06.snapshot.view.pitch<.04');p.keyboard.up('ArrowUp')
   p.wait_for_timeout(300);p.mouse.down();p.wait_for_timeout(450);p.mouse.up();p.wait_for_timeout(1700)
  save(key,p.evaluate("({snap:V06.snapshot,trace:V06.trace,stats:V06.stats083})"));p.close()
def gait(b):
 for ver in [2,3]:
  p=page(b,ver);prep(p,8)
  p.evaluate("""()=>{window.rows=[];function read(){let s=V06.snapshot,h=V06.humanBodies.player;rows.push([s.sim,s.feet,h.metrics().feet,s.stance.pocket,h.arms.geometry.index.count,s.view]);requestAnimationFrame(read)}read()}""")
  p.keyboard.press('v');p.keyboard.press('w');p.wait_for_timeout(100)
  for key,duration in [('w',480),('s',130),('a',350),('d',160)]:
   p.keyboard.down(key);p.wait_for_timeout(duration);p.keyboard.up(key)
  p.wait_for_timeout(600);save('gait'+str(ver),p.evaluate('rows'))
  p.keyboard.press('v');p.keyboard.down('ArrowDown');p.wait_for_timeout(770);p.keyboard.up('ArrowDown');p.screenshot(path=out/('down'+str(ver)+'.png'))
  p.keyboard.press('Escape');p.click('#resumeBtn');p.wait_for_timeout(100)
  print('resume',ver,p.evaluate('V06.snapshot.feet'),flush=True);p.close()
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 for test in sys.argv[1:]:globals()[test](b)
 b.close()