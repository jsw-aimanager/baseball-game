from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(__file__).resolve().parent.parent.joinpath("캐치볼-0.4.html").read_text()
with sync_playwright() as api:
 for gpu in [False,True]:
  b=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader' if gpu else '--disable-webgl'])
  page=b.new_page(offline=True,viewport={'width':1280,'height':800})
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html)
  mobile=b.new_page(offline=True,viewport={'width':385,'height':932})
  mobile.set_content(html)
  mobile.wait_for_function('queue.length===3',timeout=8000)
  layout=mobile.evaluate("""()=>{
   throwPowerPanel.hidden=false;
   const box=e=>{const r=e.getBoundingClientRect();return {left:r.left,top:r.top,right:r.right,bottom:r.bottom}};
   return {power:box(throwPowerPanel),footer:box(document.querySelector('footer')),
    header:box(document.querySelector('header')),score:box(document.querySelector('#score'))}
  }""")
  overlap=layout['power']['left']<layout['footer']['right'] and layout['power']['right']>layout['footer']['left'] and layout['power']['top']<layout['footer']['bottom'] and layout['power']['bottom']>layout['footer']['top']
  assert not overlap and layout['power']['top']>=layout['header']['bottom'] and layout['score']['right']<=385,layout
  print('mobile layout',flag,'no panel overlap',flush=True)
  mobile.close()
  page.wait_for_function('queue.length===3',timeout=8000)
  page.locator('#guideBtn').click();page.locator('#guideBack').click();page.locator('#startBtn').click()
  page.wait_for_function('released')
  page.keyboard.press('Escape')
  snapshot='JSON.stringify([clock(),releaseAt,active.p,stage,active.arrival,lastAiRelease,total,tries,queue.length])'
  before=page.evaluate(snapshot)
  page.locator('#pauseCfg').click();page.locator('#fov').fill('46');page.keyboard.press('KeyW')
  page.wait_for_timeout(5100 if not gpu else 150)
  assert before==page.evaluate(snapshot)
  page.keyboard.press('Escape');assert page.locator('#pausePanel').is_visible()
  page.keyboard.press('Escape')
  # Real input aims at the pocket before the contact, without clicking.
  xy=page.evaluate("""()=>{const [x,y]=active.contact;let lo=-.5,hi=.5;
   for(let i=0;i<40;i++){const m=(lo+hi)/2,ht=1.40-m*1.62-.46*Math.max(0,Math.min(1,(m-.08)*2.45));if(ht>y)lo=m;else hi=m}
   return [w*(.5+x/1.45),h*(.5+(lo+hi)/2)]}""")
  page.mouse.move(*xy)
  page.wait_for_function("stage==='held'",timeout=3500)
  assert page.evaluate("caught.zone==='pocket'&&!rushed")
  first=page.evaluate("lastAiRelease")
  page.mouse.click(640,385);page.wait_for_function("stage==='finish'",timeout=4000)
  print('live return',gpu,page.locator('#msg').inner_text(),flush=True)
  page.wait_for_function("(t)=>lastAiRelease>t",arg=first,timeout=9000)
  gap=page.evaluate("lastAiRelease")-first
  assert gap>=5000
  print('game-clock release gap',gap,flush=True)
  page.keyboard.press('Escape');page.locator('#exitBtn').click()
  page.wait_for_function("queue.length===3&&!running&&total===0")
  # Reproduce low, seeded tosses at moving pocket crossings.
  result=page.evaluate("""()=>{
    const examples={};const R=BallPhysics.R;
    for(let n=3;n<200&&Object.keys(examples).length<2;n+=4){
      const f=prepare(pitchConditions(921,n));const target=f.contact;
      if(target[1]<.04||target[1]>.32)continue;
      const before=position(f,f.arrival-.003),after=position(f,f.arrival+.003);
      const kind=before[1]>after[1]?'descending':'bounced';
      if(examples[kind])continue;
      const now=10000;releaseAt=now;active=f;released=true;
      const hit=now+f.arrival*1000,start=hit-210;scoops=[start];
      motion.splice(0,motion.length,{t:0,x:0,z:-.105,vx:0,vz:0});
      const to={x:target[0],y:target[1]+.46+.25,look:1};
      inputs=[{t:0,from:to,to}];
      for(const frameMs of [8.33,80,450]){
       let trial=null;for(let t=now;t<=now+2200&&!trial;t+=frameMs)trial=crossing(t);
       if(!trial||Math.abs(trial.arrival-f.arrival)>.000001)throw Error('frame partition')
      }
      const event=crossing(hit+100),pose=poseAt(now+event.arrival*1000);
      const flipped=receive(event,{...pose,normal:[0,0,-1]});if(flipped.zone==='pocket')throw Error('orientation');
      const zone=receive(event,pose).zone;if(zone!=='pocket')throw Error('scoop '+zone);
      const outcomes=[start-600,start+600].map(stamp=>{scoops=[stamp];const late=crossing(hit+150);return receive(late,poseAt(now+late.arrival*1000)).zone});
      scoops=[start];const previous=crossing(hit+200);
      const out=receive(event,{...pose,x:pose.x+.4}).zone;
      if(out!=='miss'||Math.abs(previous.arrival-event.arrival)>1e-7||outcomes.some(x=>x==='pocket'))throw Error('scoop guards');
      examples[kind]={height:target[1],outcomes,out};
    }return examples
  }""")
  print(result,flush=True);assert set(result)=={'descending','bounced'};assert not errors,errors
  b.close()
