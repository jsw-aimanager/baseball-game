from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as a:
 b=a.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(offline=False,viewport={'width':1280,'height':800});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto('http://localhost:3002/game/v05-unified/');p.locator('#startBtn').click()
 p.wait_for_function('released');p.evaluate('requestAnimationFrame=()=>0');p.wait_for_timeout(80)
 # Freeze RAF scheduling, then use normal keyboard handler and collision entry point at recorded game times.
 p.evaluate("""()=>{
 requestAnimationFrame=()=>0;const now=clock();releaseAt=now-30;window.assistTestAt=now;Unified.resetForFixture();stage='receive';retargetPending=false;
 motion.splice(0,motion.length,{t:0,x:0,z:0,vx:0,vz:0});
 const to={x:0,y:1.4,look:0};inputs=[{t:now-20,from:to,to}];scoops=[];lastGazeMove=now-10;
 active={p:{...queue[0].p},dt:.002,end:.5,arrival:.2075,xyz:Float64Array.from(Array.from({length:251},(_,i)=>[.16,1.4,4.15-i*.04]).flat())};
 }""")
 p.keyboard.press('Shift')
 assert p.evaluate('!!assistPlan')
 result=p.evaluate("""()=>{const at=releaseAt+220;resolveContact(at);return {stage,zone:caught.zone,label:caught.label}}""")
 assert result['stage']=='transfer' and result['zone']=='pocket',result
 print('keyboard Shift -> actual crossing',result)
 # No game-time movement or assist advance while paused.
 p.keyboard.press('Escape');snap=p.evaluate('JSON.stringify([clock(),assistOffset(clock()),caught,stage])');p.wait_for_timeout(200)
 assert snap==p.evaluate('JSON.stringify([clock(),assistOffset(clock()),caught,stage])')
 p.keyboard.press('Escape')
 for quick in [True,False]:
  p.evaluate("""q=>{stage=q?'transfer':'held';throwPlan=null;returnResolved=false;caught={zone:'pocket',grip:.15,offset:[0,0]};
  beginReturn({quick:q,x:w/2,y:h/2},clock(),.8)}""",quick)
  p.wait_for_function('outgoing')
  assert p.evaluate('rushed&&throwPlan.rushed') if quick else p.evaluate('!rushed&&!throwPlan.rushed')
  print('return snapshot quick',quick,p.evaluate('({grip:throwPlan.grip,skill:throwPlan.skill,speed:throwPlan.params.speed})'))
 # Test the actual return resolver with a reachable centered flight and an unreachable wide flight.
 outcomes=p.evaluate("""()=>{
 const values=[];
 for(const tx of [0,3]){
  const base={...queue[0].p,speed:77,distance:18,rx:0,ry:1.7,extension:1,tx,ty:1.42,wind:[0,0,0],seamExperiment:false};
  outgoing=tx===0?prepare(aimAtTarget(base,0,1.42)):prepare({...base,yaw:12,pitch:7});returnResolved=false;stage='throw';
  const now=clock();releaseAt=now-(outgoing.arrival+.01)*1000;
  frame(performance.now());values.push({resolved:returnResolved,caught:partnerCaught,stage})
 }return values
 }""")
 assert outcomes[0]['resolved'] and outcomes[0]['caught'] and outcomes[1]['resolved'] and not outcomes[1]['caught'],outcomes
 assert not errors,errors
 print('actual AI outcomes',outcomes);b.close()
