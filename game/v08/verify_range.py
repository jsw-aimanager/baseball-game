"""Playwright inputs. Fast mode advances the game's actual 2 ms loop between events."""
from pathlib import Path
exec(Path(__file__).with_name('verify_contact.py').read_text().split('with sync_playwright() as api:')[0])
import math,os
probe="""
 if(side==='player'&&ball.lastThrower==='partner'){
  const body=humanBodies.player,S=wp(body.leftShoulder),W=wp(body.leftWrist),O=socket.position.clone().sub(W);
  const row={ms:sim-ball.releasedAt,p:arr(ball.p),v:arr(ball.v),pocket:arr(socket.position),normal:arr(normal),dot:ball.v.dot(normal),gap:distance,radius,legal,
   shoulder:arr(S),wrist:arr(W),arm:W.distanceTo(S),required:closest.clone().sub(O).distanceTo(S),reach:.605*player.root.scale.x,
   target:arr(actors.player.armTarget),reflex:!!actors.player.reflex,feet:feet(sim),view:[cameraYaw,cameraLookTarget]};
  if(row.ms%20===0||distance<.55)window.samples.push(row);
 }
"""
assert source.count(' if(distance<.65&&ticks')==1
source=source.replace(' if(distance<.65&&ticks',probe+' if(distance<.65&&ticks')
end,tail=source.rsplit('</script>',1)
source=end+"""
window.samples=[];
window.advanceTo=async ms=>{
 for(let i=0;i<4000;i++){
  if(pending.size){await new Promise(r=>setTimeout(r,10));continue}
  if(ball.owner==='player'||(!ball.owner&&sim-ball.releasedAt>=ms))return;
  step(.002)
 }
 throw Error('advance timeout')
};
"""+'</script>'+tail
live=bool(os.getenv('LIVE'))
if not live: source=source.replace('tick(real){const now=clock(real);','tick(real){if(running)return;const now=clock(real);')
def run(b,d,dx,dy,shift):
 p,errors=local_page(b,source)
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',str(d));p.fill('#session-seed','15')
 p.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.mouse.move(285,210);p.click('#startBtn')
 p.wait_for_function('V06.snapshot.locked');p.keyboard.press('r')
 if not os.getenv('LOCKED'):
  p.evaluate('document.exitPointerLock()');p.wait_for_function('!V06.snapshot.locked')
  p.mouse.move(285,210)
 if dx or dy:p.mouse.move(285+dx,210+dy)
 # Optional test-only centering after OS pointer lock exit. No ball data.
 if os.getenv('CHECK_VIEW'):
  x,y=285+dx,210+dy
  for _ in range(3):
   view=p.evaluate('V06.snapshot.view')
   ux=round((.159+.003*dx-view['yaw'])/.003)
   uy=round((.0225+.0025*dy-view['pitch'])/.0025)
   if not ux and not uy:break
   x+=ux;y+=uy
   p.mouse.move(x,y)

 def advance(ms):
  if live:p.wait_for_function("ms=>V06.snapshot.owner==='player'||V06.trace.some(e=>e.type==='release'&&V06.snapshot.sim-e.t>=ms)",arg=ms,timeout=20000)
  else:p.evaluate('ms=>advanceTo(ms)',ms)
 if shift:
  advance(shift);p.keyboard.press('Shift')
 advance({8:520,16:960,28:1720}[d])
 rows=p.evaluate('samples')
 events=p.evaluate("V06.trace.filter(e=>['release','parry','pocket-contact','catch','edge','parry-blocked'].includes(e.type))")
 assert not errors and rows,(errors,events)
 near=min(rows,key=lambda x:x['gap'])
 caught=p.evaluate("V06.snapshot.owner==='player'")
 p.close()
 print(d,dx,dy,shift,caught,near['ms'],round(near['gap'],4),*[list(map(lambda a:round(a,3),near[k])) for k in ['p','pocket','target','view']],round(near['required'],3),round(near['reach'],3),[(e.get('accepted'),e.get('reason')) for e in events if e['type']=='parry'],flush=True)
 return dict(locked=bool(os.getenv('LOCKED')),d=d,dx=dx,dy=dy,shift=shift,live=live,caught=caught,near=near,events=events,samples=rows)
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 results=[]
 for spec in json.loads(os.getenv('CASES','[[8,0,0,0],[16,0,0,0],[28,0,0,0],[16,0,0,520],[28,0,0,1150]]')):
  results.append(run(b,*spec))
  args.output.write_text(json.dumps(results,separators=(',',':')))
 b.close()
