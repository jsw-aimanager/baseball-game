"""Separate the partner's chosen point from the user's post-release stance."""
from pathlib import Path
folder=Path(__file__).resolve().parent
exec((folder/'roll_route.py').read_text().split('def run(b,key')[0])
import re
anchor=re.search(r'aimTarget=[^;]+;releaseProbe.root.position',source).group(0).split(';')[0]+';'
assert source.count(anchor)==1
source=source.replace(anchor,anchor+"""
 const pos=n=>wp(humanBodies.player.body.skeleton.getBoneByName(n));
 (window.partnerAims??=[]).push({t:sim,low:actors.player.low,held:crouchHeld,
   target:arr(aimTarget),old:arr(wp(player.bones.chest)),spine1:arr(pos('Spine1')),spine2:arr(pos('Spine2')),
   shoulders:arr(pos('LeftArm').lerp(pos('RightArm'),.5)),hip:arr(pos('Hips'))});
""")
def trial(b,d,mode):
 p,errors=local_page(b,source)
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber',str(d));p.fill('#session-seed','15')
 p.evaluate("""()=>{for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value=1500;
    document.querySelector('#pitch-partner-speed').value=60}""")
 p.select_option('#shadow-mode','off');p.click('#cfgBack')
 p.mouse.move(285,210);p.click('#startBtn');p.wait_for_function('V06.snapshot.locked')
 def step(ms):p.evaluate('ms=>advanceTo(ms)',ms)
 if mode=='pre':p.keyboard.down('c')
 step(120)
 if mode=='post':p.keyboard.down('c')
 if mode!='standing':
  p.keyboard.down('ArrowDown');step(400);p.keyboard.up('ArrowDown')
 step(3000)
 rec=p.evaluate("""()=>({aims:partnerAims,release:V06.trace.find(e=>e.type==='release'),owner:V06.snapshot.owner,
  closest:samples.reduce((a,b)=>a.gap<b.gap?a:b),samples})""")
 assert not errors and rec['release'],errors
 rec.update(distance=d,mode=mode)
 a=rec['aims'][-1]
 print(d,mode,a['t'],round(a['low'],3),*[round(a[k][1],4) for k in ['target','spine1','spine2','shoulders']],rec['owner'],flush=True)
 p.close();return rec
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for d in [16,8,28]:
  group=[]
  for mode in ['standing','post','pre']:
   rec=trial(b,d,mode);results.append(rec);group.append(rec)
   args.output.write_text(json.dumps(results,separators=(',',':')))
  assert all(group[0]['release'][k]==group[1]['release'][k] for k in ['p','v','w','q'])
  assert group[2]['aims'][-1]['low']>.95
 b.close()
