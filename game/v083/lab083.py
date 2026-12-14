from bench083 import *
src=Path('game/캐치볼-0.8.3.html').read_text('utf8')
def fixture(b,name,s):
 p=b.new_page()
 code="""window.exercise=(gap,hand,mode)=>{
 window.stop083=true;start();readyAt=Infinity;
 for(let i=0;i<20;i++)step(.002);
 partner.root.position.set(0,0,1.2+(1.2-gap));
 ball.owner=null;ball.phase=mode==='floor'?'flight':mode;
 ball.p.set(0,BallPhysics.R,1.2);ball.v.set(0,0,mode==='rolling'?.08:0);ball.lastThrower='partner';ball.releasedAt=0;ball.releaseTick=-1000;
 cameraYaw=Math.PI;bodyYaw=-Math.PI;cameraLookTarget=1;cameraLook=1;
 if(mode==='floor'){
  ball.p.y+=.002;ball.v.set(0,-5,0);
  const real=contactFrame;
  contactFrame=(side,h)=>side==='partner'?real(side,h):{...real(side,h),position:new T.Vector3(0,BallPhysics.R,1.2),normal:new T.Vector3(0,1,0)};
 }
 if(hand)requestPickup(hand);
 for(let i=0;i<(mode==='floor'?1:1250)&&!ball.owner;i++)step(.002);
 return {gap,hand,mode,owner:ball.owner,trace:trace.filter(e=>['pickup-ai-priority','pickup-request','ground','pocket-contact'].includes(e.type)),v:arr(ball.v)}
};"""
 head,tail=s.replace('tick(real){const now','tick(real){if(window.stop083)return;const now').rsplit('</script>',1)
 p.route('http://localhost:8833/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=head+code+'</script>'+tail))
 p.goto('http://localhost:8833/');p.wait_for_function('!!window.exercise')
 a=p.evaluate("""()=>['rest','rolling'].flatMap(mode=>[.55,.65,.70,.75].flatMap(gap=>['bare','glove',null].map(hand=>exercise(gap,hand,mode)))).concat(exercise(.7,null,'floor'))""")
 print(name,[(v['mode'],v['gap'],v['hand'],v['owner']) for v in a if v['gap']==.7],flush=True)
 (out/(name+'.json')).write_text(json.dumps(a));p.close()
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 orig=Path('game/캐치볼-0.8.2.html').read_text('utf8');fixture(b,'originalBoundary',orig)
 fixture(b,'experimentalBoundary',src)
 b.close()
