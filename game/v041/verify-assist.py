from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as a:
 for gpu in [False,True]:
  b=a.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--enable-unsafe-swiftshader' if gpu else '--disable-webgl'])
  p=b.new_page(offline=True,viewport={'width':1280,'height':800});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_content(Path(__file__).resolve().parent.parent.joinpath('캐치볼-0.4.1.html').read_text());p.wait_for_function('queue.length===3')
  result=p.evaluate("""()=>{
   const param={...queue[0].p};stage='receive';released=true;releaseAt=0;targetDistance=18;
   motion.splice(0,motion.length,{t:0,x:0,z:0,vx:0,vz:0});
   const to={x:0,y:1.4,look:0};inputs=[{t:0,from:to,to}];scoops=[];
   active={p:param,dt:.002,end:.5,arrival:.2075,xyz:Float64Array.from(Array.from({length:251},(_,i)=>[.16,1.4,4.15-i*.04]).flat())};
   const event={p:param,contact:[.16,1.4,.15],incoming:[0,0,1],arrival:.2};
   lastGazeMove=20;assistPlan=null;const off=receive(event,poseAt(200)).zone;
   const accepted=beginAssist(30),on=receive(event,poseAt(200)).zone;
   const split=[50,90,200].map(t=>poseAt(t));const direct=poseAt(200);
   assistPlan=null;const late=beginAssist(170);assistPlan=null;inputs=[{t:-1000,from:to,to}];lastGazeMove=-Infinity;const alone=beginAssist(30);
   inputs=[{t:0,from:{...to,x:-.5},to:{...to,x:-.5}}];assistPlan=null;lastGazeMove=20;const wrong=beginAssist(30);
   inputs=[{t:0,from:to,to}];assistPlan=null;const far=beginAssist(-200);
   const velocity=(v)=>{caught={zone:'pocket',armSpeed:v};stage='transfer';contactEvent={arrival:0};return recoil(45)};
   return {off,accepted,on,late,alone,wrong,far,partition:JSON.stringify(split[2])===JSON.stringify(direct),slow:velocity(0),fast:velocity(1.4)};
  }""")
  assert result['accepted'] and result['on']=='pocket' and result['off']!='pocket',result
  assert not any(result[k] for k in ['late','alone','wrong','far']),result
  assert result['partition'] and result['fast']>result['slow']
  assert not errors,errors
  print(gpu,result,flush=True);b.close()
