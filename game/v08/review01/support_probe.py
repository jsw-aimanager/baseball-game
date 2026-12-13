"""In-game foot stage, ankle and skinned heel checks. Do not count a swing as slide."""
from pathlib import Path
folder=Path(__file__).resolve().parent
exec((folder/'ground_probe.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST+="""
window.sampleSupport=(until)=>{
 const samples=[];
 while(sim-startGround<until){
  step(.002);
  if(ticks%4)continue;
  const h=humanBodies.player,m=h.metrics();
  samples.push({ms:sim-startGround,actor:arr(player.root.position),hips:m.pelvis,feet:m.feet,owner:ball.owner});
 }
 return samples;
}
"""
def measure(rows):
 out=[]
 for side in ['Left','Right']:
  prev=None;anchor=None;worst=step=height=0;swings=0;minimum=10
  for row in rows:
   f=row['feet'][side]
   if f['stage']!='support':
    if prev:swings+=1
    prev=anchor=None;continue
   heel=f['heel'][::2]
   minimum=min(minimum,f['lowest']);height=max(height,f['lowest'])
   if prev:
    step=max(step,math.dist(heel,prev));worst=max(worst,math.dist(heel,anchor))
   else:anchor=heel
   prev=heel
  out.append([swings,*[round(x*1000,2) for x in [step,worst,minimum,height]]])
 return out
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for name,x,z,commands in [
  ('idle',.02,-.42,[]),('c',.02,-.42,[(200,'c'),(1400,'-c')]),
  ('near-e',.02,-.42,[(200,'e')]),('near-q',-.12,-.42,[(200,'q')]),
  ('center-e',.02,-.27,[(200,'c'),(600,'e')]),('center-q',-.12,-.27,[(200,'c'),(600,'q')]),
  ('far-e',.02,-.92,[(200,'e')]),('far-q',-.12,-.92,[(200,'q')]),
  ('walk-c',.02,-.42,[(200,'d'),(600,'-d'),(608,'c'),(1600,'-c')]),
  ('c-walk',.02,-.42,[(200,'c'),(600,'a'),(1152,'-a'),(1600,'-c')]),
  ('step-turn',.02,-.42,[(200,'ArrowRight'),(600,'-ArrowRight'),(608,'c'),(1600,'-c')])]:
  p,errors=local_page(b,instrument(source))
  p.evaluate('a=>groundSetup(a)',dict(x=x,z=z,speed=0,crouch=0))
  rows=[]
  for t,k in commands+[(3200,'')]:
   rows+=p.evaluate('t=>sampleSupport(t)',t)
   if k in ['e','q']:p.keyboard.press(k)
   elif k.startswith('-'):p.keyboard.up(k[1:])
   elif k:p.keyboard.down(k)
  assert not errors,errors
  summary=measure(rows)
  print(name,summary,rows[-1]['owner'],flush=True)
  results.append(dict(name=name,summary=summary,rows=rows))
  args.output.write_text(json.dumps(results,separators=(',',':')))
  p.close()
 b.close()
