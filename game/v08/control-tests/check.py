"""Use production JS, a deterministic clock, real edit inputs and the real worker."""
from pathlib import Path
import math
base=Path(__file__).resolve().parents[1]
__file__=str(base/"verify_phase.py")
exec((base/'verify_phase.py').read_text().split('\nwith sync_playwright() as api:')[0].replace('Path(__file__)',"(base/'verify_phase.py')"))
TEST+="""
window.checkControl=()=>{
 const set=(who,k,v)=>controlId(who,k).value=v;
 const reset=()=>pitchCounts.partner=pitchCounts.player=0;
 const next=s=>conditions(s,.82);
 const pair=(a,b)=>{reset();const ref=[next(a),next(a)];
  reset();set(b,'gain',2);next(b);const test=[next(a),next(a)];set(b,'gain',1);
  if(JSON.stringify(test)!==JSON.stringify(ref))throw Error('side leak');return test[1].control.index};
 const sides=[pair('player','partner'),pair('partner','player')];
 const gains=[0,1,1.5,2].map(g=>{
  reset();set('player','gain',g);
  for(const k of ['x','y','z','yaw','elevation'])set('player',k,2);
  return next('player').control;
 });
 const h=humanBodies.player.chestAim;
 const goal=()=>arr(wp(h)),origin=goal();
 player.root.position.add(new T.Vector3(.31,.14,-.27));
 const moved=goal();player.root.scale.y*=1.1;const taller=goal();
 set('partner','gain',0);
 for(const [k,,,max] of controlFields.slice(1))set('partner',k,max);
 const D=k=>document.getElementById('pitch-partner-'+k);
 D('speed').value=180;D('rpm').value=5500;D('gyro').value=89;
 let m=[0,0],peak=0;
 for(let i=0;i<2048;i++){
  const p=conditions('partner',1),s=p.control.sampled;
  const v=directed(new T.Vector3(0,0,-1),p);
  if(!(p.speed<=180&&p.speed>0&&p.rpm<=5500&&p.rpm>=0&&Math.abs(p.gyro)<=90&&Math.abs(p.axis)<=180&&
   Math.abs(v.length()-1)<1e-10&&Math.abs(Math.hypot(...BallPhysics.spin(p))-p.rpm*Math.PI/30)<1e-9&&
   Math.abs(Math.hypot(...BallPhysics.initial(p))-1)<1e-10))throw Error('invalid');
  m[0]+=s.yaw/2048;m[1]+=s.elevation/2048;peak=Math.max(peak,p.speed);
 }
 return {sides,gains,origin,moved,taller,peak,meanDegrees:m};
};
"""
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 p,errors=local_page(b,instrument(source))
 p.evaluate('initPhase()')
 result=p.evaluate('checkControl()')
 print(result,flush=True)
 assert not errors and max(map(abs,result['meanDegrees']))<1
 assert math.dist(result['moved'],[a+b for a,b in zip(result['origin'],[.31,.14,-.27])])<1e-9
 assert result['taller'][1]>result['moved'][1]
 for g in result['gains']:
  assert g['nominal']==result['gains'][0]['nominal']
  for k in ('speed','rpm','axis','gyro','yaw','elevation','phaseDelta'):
   n=g['nominal'].get(k,0)
   assert abs(g['sampled'][k]-n-(2-g['gain'])*(result['gains'][1]['sampled'][k]-n))<1e-8
 p.close()
 p,errors=local_page(b,instrument(source))
 p.evaluate("""()=>{for(const [id,v] of [['control-player-x',1.6],['control-partner-gain',1.4],['pitch-player-speed',111]]){
 let f=document.getElementById(id);f.value=v;f.dispatchEvent(new Event('change'))}}""")
 p.reload();p.wait_for_function('!!window.V06')
 result['saved']=[p.input_value('#'+k) for k in ['control-player-x','control-partner-gain','pitch-player-speed']]
 assert result['saved']==['1.6','1.4','111'] and not errors
 p.close()
 rows=[]
 for trial in ['base','repeat','phase','xyz','direction']:
  p,errors=local_page(b,instrument(source))
  p.evaluate('initPhase()')
  p.evaluate("""t=>{
    const field=k=>document.getElementById('control-player-'+k);
    if(t==='phase'){field('phase').value=180;field('edit').checked=true;}
    if(t==='xyz')for(const k of ['x','y','z'])field(k).value=2;
    if(t==='direction')field('yaw').value=field('elevation').value=3;
  }""",trial)
  p.keyboard.press('r');p.evaluate('editNow()');p.click('#fourGrip');p.click('#gripApply')
  row=p.evaluate('finishPhase()')
  assert not errors and row['release']['socketError']==0
  rows.append(row);p.close()
 result['runs']=rows
 args.output.write_text(json.dumps(result,indent=1))
 a,b,c,d,e=[r['release'] for r in rows]
 assert a==b
 assert all(a[k]==c[k] for k in ['p','v','w']) and a['q']!=c['q']
 angle=math.degrees(2*math.acos(sum(x*y for x,y in zip(a['q'],c['q']))))
 assert abs(angle-abs(c['params']['control']['sampled']['phaseDelta']))<1e-7
 assert a['v']==d['v'] and a['w']==d['w'] and 0.0001<math.dist(a['p'],d['p'])<.04
 assert a['v']!=e['v'] and math.isclose(math.hypot(*a['v']),math.hypot(*e['v']))
 print('PASS',angle,math.dist(a['p'],d['p']))
