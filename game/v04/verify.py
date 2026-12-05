import math
from pathlib import Path
from playwright.sync_api import sync_playwright
html=Path(__file__).resolve().parent.parent.joinpath("캐치볼-0.4.html").read_text(encoding="utf-8")
with sync_playwright() as api:
 for gpu in [False,True]:
  b=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader' if gpu else '--disable-webgl'])
  page=b.new_page(offline=True,viewport={'width':1280,'height':800})
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html)
  defaults=page.evaluate("()=>({player:pitchDefaults.player.speed,partner:pitchDefaults.partner.speed,playerRpm:pitchDefaults.player.rpm,partnerRpm:pitchDefaults.partner.rpm,seam:seamExperimentToggle.checked})")
  assert defaults['player']==100 and defaults['partner']==100 and defaults['seam'],defaults
  assert all(1000<=defaults[side]<=2500 and defaults[side]%100==0 for side in ['playerRpm','partnerRpm']),defaults
  randomized_rpm=page.evaluate("()=>{const previous=[pitchDefaults.player.rpm,pitchDefaults.partner.rpm];randomizeGameRpms();return {previous,next:[pitchDefaults.player.rpm,pitchDefaults.partner.rpm]}}")
  assert all(1000<=rpm<=2500 and rpm%100==0 for rpm in randomized_rpm['next']),randomized_rpm
  assert all(new!=old for old,new in zip(randomized_rpm['previous'],randomized_rpm['next'])),randomized_rpm
  ai_power=page.evaluate("""()=>{
   const settings={speed:100,rpm:1600,axis:7,gyro:10,phase:180,rx:-.28,ry:1.72,extension:1.25,drag:.34,seam:.07,distance:17.2};
   return Array.from({length:16},(_,i)=>pitchConditions(921,i+1,false,true,settings).power)
  }""")
  assert len(set(ai_power))>1 and all(.8<=power<=1 for power in ai_power),ai_power
  variation=page.evaluate("""()=>{
   const settings={speed:115,rpm:2600,axis:90,gyro:0,phase:0,rx:.2,ry:1.9,extension:1.5,drag:.4,seam:.1,distance:30};
   const first=pitchConditions(921,1,false,true,settings),second=pitchConditions(921,2,false,true,settings);
   return {first,second}
  }""")
  assert variation['first']['distance']==30
  for field in ['speed','rpm','axis','gyro','phase','rx','ry','extension','drag','seam']:
   assert variation['first'][field]!=variation['second'][field],variation
  fielding=page.evaluate("""()=>{
   const high=aiFieldingPlan({arrival:1.2,contact:[.2,1.95,0]},320);
   const low=aiFieldingPlan({arrival:1.2,contact:[-.3,.95,0]},320);
   return {high,low}
  }""")
  assert fielding['high']['caught'] and fielding['high']['jump']>0 and abs(fielding['high']['bodyX'])>0,fielding
  assert fielding['low']['caught'] and fielding['low']['crouch']>0,fielding
  catch_forgiveness=page.evaluate("""()=>{
   const pose={x:0,y:1.4,roll:0,normal:[0,0,1],open:1,body:0};
   const event=x=>({contact:[x,1.4,0],incoming:[0,0,1]});
   return {near:receive(event(.10),pose).zone,far:receive(event(.18),pose).zone}
  }""")
  assert catch_forgiveness=={'near':'pocket','far':'miss'},catch_forgiveness
  depth_reach=page.evaluate("""()=>{
   const trial=slope=>{
    const settings={speed:100,rpm:1080,axis:7,gyro:10,phase:180,rx:-.28,ry:1.72,extension:1.25,drag:.34,seam:.07,distance:17.2};
    const p=pitchConditions(921,3,false,true,settings);p.wind=[0,0,0];p.seamExperiment=true;p.seamHeightMm=.7874;
    const f=prepare(p),now=10000;stage='receive';active=f;releaseAt=now;released=true;gloveOpenAt=0;cameraYaw=0;cameraLook=0;scoops=[];
    motion.splice(0,motion.length,{t:0,x:0,z:-.105,vx:0,vz:0});
    let lo=0,hi=f.arrival+.2;for(let i=0;i<36;i++){const mid=(lo+hi)/2;if(position(f,mid)[2]-glovePlaneAt(now+1000*mid)>0)lo=mid;else hi=mid}
    const center=(lo+hi)/2;
    for(let i=0;i<f.xyz.length/3;i++)f.xyz[i*3]+=slope*(i*f.dt-center);
    const ball=position(f,center),to={x:ball[0]-.15,y:ball[1],look:0};inputs=[{t:0,from:to,to}];
    const eventAt=t=>{const contact=position(f,t),prior=position(f,Math.max(0,t-.001));return {arrival:t,contact,incoming:BallPhysics.unit(contact.map((n,j)=>prior[j]-n)),p:f}};
    const centerZone=receive(eventAt(center),poseAt(now+center*1000)).zone,event=crossing(now+(f.end+.5)*1000);
    const centerPose=poseAt(now+center*1000);
    return {centerZone,zone:event&&receive(event,poseAt(now+event.arrival*1000)).zone,
     depth:event&&event.contact[2]-glovePlaneAt(now+event.arrival*1000),extension:centerPose.z-feet(now+center*1000).z}
   };
   return {front:trial(15),back:trial(-15)}
  }""")
  for side in ['front','back']:
   sample=depth_reach[side]
   assert sample['centerZone']=='miss' and sample['zone']=='pocket' and .08<abs(sample['depth'])<.12 and abs(sample['extension']-.15)<.01,sample
  assert depth_reach['front']['depth']>0 and depth_reach['back']['depth']<0,depth_reach
  depth_order=page.evaluate("""()=>{
   cameraYaw=0;lookDown=0;viewSin=0;viewCos=1;body=0;bodyZ=0;eyeY=1.65;
   partnerPosition={x:0,y:0};partnerTarget={x:0,y:1.22,z:targetDistance-.08};
   return {front:ballBehindPartner([0,1.2,targetDistance-1]),behind:ballBehindPartner([0,1.2,targetDistance+1]),
    mitt:ballBehindPartnerMitt([0,1.22,targetDistance])}
  }""")
  assert not depth_order['front'] and depth_order['behind'] and depth_order['mitt'],depth_order
  glove_visibility=page.evaluate("""()=>{
   const saved={stage,body,bodyZ,hand,aimCursor,gloveOpenAt},now=clock(),foot=feet(now);
   stage='receive';body=foot.x;bodyZ=foot.z;hand={x:0,y:eyeY};aimCursor={x:w/2,y:h/2};gloveOpenAt=now-500;
   front.clearRect(0,0,w,h);gloveBack.clearRect(0,0,w,h);glove(now,null,null);
   const pixels=gloveBack.getImageData(0,0,gloveBackLayer.width,gloveBackLayer.height).data;
   let visible=0;for(let i=3;i<pixels.length;i+=4)if(pixels[i])visible++;
   stage=saved.stage;body=saved.body;bodyZ=saved.bodyZ;hand=saved.hand;aimCursor=saved.aimCursor;gloveOpenAt=saved.gloveOpenAt;
   front.clearRect(0,0,w,h);gloveBack.clearRect(0,0,w,h);
   return visible
  }""")
  assert glove_visibility>100,glove_visibility
  rotated_aim=page.evaluate("""()=>{
   stage='held';cameraYaw=.55;cameraLook=.3;lookDown=.3;viewSin=Math.sin(.89*lookDown);viewCos=Math.cos(.89*lookDown);eyeY=1.65-.46*lookDown;
   const point=project(0,1.35,targetDistance),aim=aimAtPartner(point[0],point[1],clock());
   return aim.target
  }""")
  assert abs(rotated_aim[0])<1e-6 and abs(rotated_aim[1]-1.35)<1e-6,rotated_aim
  page.evaluate("""()=>{stage='idle';cameraYaw=0;cameraLook=0;cameraLookTarget=0;lookDown=0;viewSin=0;viewCos=1;eyeY=1.65}""")
  low_power=page.evaluate("""()=>{
   const p={...pitchConditions(921,4,false,false),distance:30,wind:[0,0,0]};
   return BallPhysics.solveAim(p,{position:[0,1.45,30],velocity:[0,0,-2],q:BallPhysics.initial(p)},[0,1.4,0],[0,0])
  }""")
  assert all(math.isfinite(angle) for angle in low_power),low_power
  return_aim=page.evaluate("""()=>{
   const p={...pitchConditions(921,1,false,false),distance:17.2,targetZ:0,wind:[0,0,0]};
   const start={position:[0,1.98,17],velocity:[0,0,-23],q:BallPhysics.initial(p)},target=[0,1.45,0];
   const angle=solveReturnAim(p,start,target,[0,0],{yaw:0,pitch:-.03});
   const speed=BallPhysics.length(start.velocity),state={...start,velocity:[speed*Math.sin(angle[0])*Math.cos(angle[1]),
    speed*Math.sin(angle[1]),-speed*Math.cos(angle[0])*Math.cos(angle[1])]};
   const flight=BallPhysics.simulate(p,angle,.002,true,-8,state,0);
   const hit=flight.home.p[1],minY=Math.min(...flight.samples.filter(s=>s.p[2]>0).map(s=>s.p[1]));
   const far={...p,distance:30};
   const fallback=solveReturnAim(far,{position:[0,1.98,30],velocity:[0,0,-13],q:BallPhysics.initial(far)},target,[.01,.02],{yaw:.1,pitch:-.02});
   return {hit,minY,angle,fallback,radius:BallPhysics.R}
  }""")
  assert abs(return_aim['hit']-1.45)<.02,return_aim
  assert return_aim['minY']>return_aim['radius']+.02,return_aim
  assert abs(return_aim['fallback'][0]-.11)<1e-8 and abs(return_aim['fallback'][1])<1e-8,return_aim
  spin_test=page.evaluate("""()=>{
   const p={...pitchConditions(921,1,false,false),distance:17.2,targetZ:0,tx:0,ty:1.45,wind:[0,0,0],rpm:2600,axis:90,gyro:0,speed:115};
   const aim=aimAtTarget(p,-.10,1.24),naive=prepare({...aim,aimTarget:undefined}),corrected=prepare({...aim,aimOffset:[0,0]});
   const shot=ThrowPhysics.release(p,{yaw:.02,pitch:.1},.85,100,310),start=shot.initial,target=[-.2,1.3,0],v=start.v,speed=BallPhysics.length(v);
   const guess=[Math.atan2(v[0],-v[2]),Math.asin(v[1]/speed)],angles=BallPhysics.solveAim(shot.params,{position:start.p,velocity:v,q:start.q},target,guess);
   const velocity=[speed*Math.sin(angles[0])*Math.cos(angles[1]),speed*Math.sin(angles[1]),-speed*Math.cos(angles[0])*Math.cos(angles[1])];
   const flight=BallPhysics.simulate(shot.params,angles,.002,true,-8,{position:start.p,velocity,q:start.q},0);
   return {naive:[naive.contact[0]+.1,naive.contact[1]-1.24],corrected:[corrected.contact[0]+.1,corrected.contact[1]-1.24],
    player:[flight.home.p[0]-target[0],flight.home.p[1]-target[1]]}
  }""")
  assert sum(error*error for error in spin_test['corrected'])<.01 and sum(error*error for error in spin_test['naive'])>.1,spin_test
  assert max(abs(error) for error in spin_test['player'])<.02,spin_test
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
  print('mobile layout',gpu,'no panel overlap',flush=True)
  mobile.close()
  page.wait_for_function('queue.length===3',timeout=8000)
  page.locator('#guideBtn').click();page.locator('#guideBack').click();page.locator('#startBtn').click()
  page.wait_for_function('released')
  ai_throw=page.evaluate("()=>({speed:active.p.speed,power:active.p.power,rpmBase:readPitchSettings('partner').rpm,seam:active.p.seamExperiment})")
  assert .78*100<=ai_throw['speed']<=1.02*100 and .8<=ai_throw['power']<=1 and 1000<=ai_throw['rpmBase']<=2500 and ai_throw['seam'],ai_throw
  speed_test=page.evaluate("""()=>{
   const base={...pitchConditions(921,1,false,false),distance:17.2,targetZ:0,tx:0,ty:1.45,wind:[0,0,0]};
   const slow=aimAtTarget({...base,speed:77},-.10,1.24),fast=aimAtTarget({...base,speed:115},-.10,1.24);
   const farBase={...base,distance:30},far=aimAtTarget(farBase,-.10,1.24);
   return {slowPitch:slow.pitch,fastPitch:fast.pitch,slowY:prepare(slow).contact[1],fastY:prepare(fast).contact[1],
    nearPitch:slow.pitch,farPitch:far.pitch,farY:prepare(far).contact[1]}
  }""")
  assert speed_test['fastPitch']<speed_test['slowPitch'],speed_test
  assert speed_test['farPitch']>speed_test['nearPitch'],speed_test
  assert abs(speed_test['fastY']-1.24)<.45 and abs(speed_test['slowY']-1.24)<.45,speed_test
  assert abs(speed_test['farY']-1.24)<.65,speed_test
  aim=page.evaluate("""()=>{const t=releaseAt+Math.min(900,targetDistance/((active.p.speed||77)/3.6)*1000),pose=poseAt(t);
   return {target:[active.p.tx,active.p.ty,active.p.targetZ],expected:[pose.x,pose.y,feet(t).z]}}""")
  assert all(abs(a-b)<1e-6 for a,b in zip(aim['target'],aim['expected'])),aim
  page.keyboard.press('Escape')
  snapshot='JSON.stringify([clock(),releaseAt,active.p,stage,active.arrival,lastAiRelease,total,tries,queue.length])'
  before=page.evaluate(snapshot)
  page.locator('#pauseCfg').click();page.locator('#fov').fill('46');page.keyboard.press('KeyW')
  page.wait_for_timeout(5100 if not gpu else 150)
  assert before==page.evaluate(snapshot)
  page.keyboard.press('Escape');assert page.locator('#pausePanel').is_visible()
  page.keyboard.press('Escape')
  # Camera look stays active while the partner's pitch is in flight.
  page.wait_for_function('released')
  beforeAim=page.evaluate("({yaw:cameraYaw,pitch:cameraLookTarget})")
  page.mouse.move(120,120);page.wait_for_timeout(100)
  assert page.evaluate("cameraYaw!==yaw&&cameraLookTarget!==pitch&&aimCursor.x===w/2&&aimCursor.y===h/2",
   arg={"yaw":beforeAim['yaw'],"pitch":beforeAim['pitch']})
  ready_pose=page.evaluate("""()=>({pose:poseAt(clock()),ready:rest,
   remaining:releaseAt+active.arrival*1000-clock()})""")
  assert ready_pose['remaining']>catchReachMs,ready_pose
  assert abs(ready_pose['pose']['x']-ready_pose['ready']['x'])<.01 and abs(ready_pose['pose']['y']-ready_pose['ready']['y'])<.01,ready_pose
  # Track the center ray to the pocket; the glove should reach only near contact.
  page.evaluate("""()=>{const [x,y,z]=active.contact,at=releaseAt+active.arrival*1000,foot=feet(at);
   const dx=x-foot.x,dy=y-(1.65-.46*cameraLook),dz=z-(foot.z-eyeDepth);
   cameraYaw=Math.atan2(dx,dz);
   cameraLookTarget=Math.max(-.6,Math.min(1.1,-Math.atan2(dy,Math.hypot(dx,dz))/.89));
   cameraLook=cameraLookTarget}""")
  page.wait_for_function("stage==='held'",timeout=3500)
  assert page.evaluate("caught.zone==='pocket'&&!rushed")
  page.mouse.move(640,385)
  page.mouse.move(640,385);page.mouse.down(button='right')
  page.wait_for_function("aiming&&aimCursor",timeout=5000)
  focus=page.evaluate("({status:throwPowerPanel.querySelector('#aimStatus').textContent,inputs:inputs.length,cursor:{...aimCursor}})")
  assert '궤적' not in focus['status'] and page.evaluate("typeof aimPreview")=='undefined',focus
  assert focus['cursor']=={'x':640,'y':400},focus
  assert page.evaluate("aiming&&focusBlend>.1&&focal>h/(2*Math.tan(Number(fov.value)*Math.PI/360))")
  heldState=page.evaluate("({inputs:inputs.length,lookTarget:cameraLookTarget,yaw:cameraYaw})")
  page.mouse.move(700,410);page.wait_for_timeout(150)
  assert page.evaluate("inputs.length===n&&cameraLookTarget!==lookTarget&&cameraYaw!==yaw&&aimCursor.x===w/2&&aimCursor.y===h/2",arg={"n":heldState['inputs'],"lookTarget":heldState['lookTarget'],"yaw":heldState['yaw']})
  page.mouse.down();page.wait_for_timeout(250)
  assert page.evaluate("!!charge&&throwChargeMeter.value>10")
  page.mouse.up(button='right');page.wait_for_function("!aiming")
  assert page.evaluate("!charge&&stage==='held'")
  page.mouse.up()
  page.mouse.down(button='right');page.wait_for_function("aiming&&aimCursor",timeout=5000)
  first=page.evaluate("lastAiRelease")
  page.mouse.move(640,400);page.wait_for_timeout(100)
  intended=page.evaluate("()=>{const a=aimAtPartner(w/2,h/2,clock());return [-a.target[0],a.target[1],targetDistance-a.target[2]]}")
  page.mouse.down();page.wait_for_timeout(650)
  charge_state=page.evaluate("({charged:throwChargeMeter.value,power:parseInt(throwPowerOutput.value,10)})")
  assert charge_state['charged']>50 and charge_state['power']>70,charge_state
  page.mouse.up()
  page.wait_for_function("stage==='windup'||stage==='throw'",timeout=3000)
  beforeLook=page.evaluate("({yaw:cameraYaw,look:cameraLook,inputs:inputs.length})")
  page.mouse.move(740,330);page.wait_for_timeout(100)
  afterLook=page.evaluate("({yaw:cameraYaw,look:cameraLook,inputs:inputs.length})")
  assert beforeLook['yaw']!=afterLook['yaw'] and beforeLook['look']!=afterLook['look'] and beforeLook['inputs']==afterLook['inputs'],(beforeLook,afterLook)
  page.mouse.up(button='right')
  page.wait_for_function("returnResolved",timeout=5000)
  assert page.evaluate('Number.isFinite(outgoing.arrival)&&outgoing.end>outgoing.arrival')
  actual=page.evaluate("outgoing.contact")
  assert sum((actual[i]-intended[i])**2 for i in range(3))**.5<.7,(actual,intended)
  flight_path=page.evaluate("""()=>{let minY=Infinity;for(let i=0;i<outgoing.xyz.length;i+=3){
    if(outgoing.xyz[i+2]<=0)break;minY=Math.min(minY,outgoing.xyz[i+1])}return {minY,radius:BallPhysics.R}""")
  if intended[1]>1:assert flight_path['minY']>flight_path['radius']+.02,(flight_path,intended)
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
      scoops=[];
      const catchAt=now+f.arrival*1000,foot=feet(catchAt),desired=target[0]-foot.x;
      let yawLo=-1.35,yawHi=1.35;
      for(let i=0;i<36;i++){cameraYaw=(yawLo+yawHi)/2;if(centerCatchAim(catchAt).x<desired)yawLo=cameraYaw;else yawHi=cameraYaw}
      const alignedYaw=(yawLo+yawHi)/2;
      if(tryAutoScoop(catchAt-300))throw Error('early auto scoop');
      cameraYaw=-1.35;const leftError=Math.abs(target[0]-foot.x-centerCatchAim(catchAt).x);
      cameraYaw=1.35;const rightError=Math.abs(target[0]-foot.x-centerCatchAim(catchAt).x);
      cameraYaw=leftError>rightError?-1.35:1.35;
      if(tryAutoScoop(catchAt-210))throw Error('offside auto scoop');
      cameraYaw=alignedYaw;
      if(!tryAutoScoop(catchAt-210))throw Error('auto scoop not triggered');
      const autoEvent=crossing(catchAt+100),autoZone=receive(autoEvent,poseAt(now+autoEvent.arrival*1000)).zone;
      if(autoZone!=='pocket')throw Error('automatic scoop '+autoZone);
      const catchPose=poseAt(now+autoEvent.arrival*1000);
      if(Math.abs(catchPose.z-feet(now+autoEvent.arrival*1000).z-.15)>.01)throw Error('forward glove reach');
      scoops=[start];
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
  page.locator('#startBtn').click();page.wait_for_function('released')
  page.mouse.move(0,0);page.wait_for_function("stage==='miss'",timeout=10000)
  page.mouse.move(700,330);page.mouse.down();page.wait_for_timeout(250)
  simple_charge=page.evaluate("({aiming,charging:!!charge,meter:throwChargeMeter.value,target:[charge.x,charge.y],center:[w/2,h/2]})")
  assert not simple_charge['aiming'] and simple_charge['charging'] and simple_charge['meter']>10 and simple_charge['target']==simple_charge['center'],simple_charge
  page.mouse.up()
  page.wait_for_function("stage==='windup'",timeout=5000)
  assert page.evaluate("caught.zone==='miss'&&throwPlan.grip===.68&&tries===1")
  assert not errors,errors
  print('miss recovery throw',gpu,'passed',flush=True)
  b.close()
