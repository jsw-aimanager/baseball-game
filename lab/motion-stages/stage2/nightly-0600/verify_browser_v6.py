import os, json, math
from pathlib import Path
from playwright.sync_api import sync_playwright
cases=json.loads(Path('suite-v6-legacy.json').read_text())
def drift(p,s,e):
 u=p[s]; return max(math.hypot(p[k][0]-u[0],p[k][2]-u[2]) for k in range(s,e+1))*1000
# Known answers: labels stay fixed while positions are mutated. A verifier that
# recomputes labels from output or anchors every frame would mask the negative.
assert math.isclose(drift([[0,0,0],[.01,0,0],[.04,0,0]],0,2),40)
checks=[]
for k,c in cases.items():
 points=c['markers']
 for side,name,a,b,ma,mb,i in c['contacts']:
  idx=0 if name=='heel' else 1
  p=points[side]['post'][idx];s,z=a-c['start'],b-c['start']
  assert abs(drift(p,s,z)-mb)<.02
  x0=p[s]; shift=[v.copy() for v in p]
  shift[z]=[x0[0]+.040,p[z][1],x0[2]]
  assert drift(shift,s,z)>=39.9999
  checks.append(k)
 assert c['stats']['bone_length_residual_mm']<.1
 assert c['contacts'], k
 # A frame classified as uncertain never gets converted into evidence of support.
 assert c['stats']['unclassified_frames']==sum(a==b==0 for a,b in zip(c['check']['left'],c['check']['right']))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE'),args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_context(viewport={'width':1320,'height':870},offline=True).new_page()
 errs=[];net=[]
 page.on('pageerror',lambda e:errs.append(str(e)))
 page.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
 page.goto(Path('캐치볼-모션-2단계-접지-v6.html').resolve().as_uri())
 page.wait_for_function('window.inspectStage2')
 assert page.locator('canvas').count()==2
 for k,d in cases.items():
  page.select_option('#testcase',k)
  page.click('#worst')
  x=page.evaluate('inspectStage2()')
  assert x['rootA'][::2]==x['rootB'][::2] and x['rootA'][1]>=x['rootB'][1]
  assert x['f']==x['worst'][6]
  assert x['worst'][5]==max(r[5] for r in d['contacts'])
  assert ('기준 초과' in page.locator('#result').inner_text())==(x['worst'][5]>20)
 for k,view in [('walk','side'),('turn','top'),('back','oblique'),('stop','front')]:
  page.select_option('#testcase',k);page.select_option('#view',view)
  page.click('#worst');page.screenshot(path=f'nightly-0600/view-{k}.png')
 page.select_option('#testcase','walk');page.select_option('#view','side')
 page.check('#bones'); page.select_option('#speed','.25')
 page.click('#play');page.wait_for_function('inspectStage2().f > inspectStage2().start + 3')
 page.click('#play');f=page.evaluate('inspectStage2().f');page.wait_for_timeout(150);assert page.evaluate('inspectStage2().f')==f
 page.click('#next');assert page.evaluate('inspectStage2().f')==f+1
 assert not errs and not net,(errs,net)
 print(f'PASS verifier: {len(cases)} clips, {len(checks)} independent drift checks, {len(checks)} +40mm injected negatives detected; offline browser rendered A/B and used all selector modes; errors=0, external requests=0.')
 print('Motion release gates are separate: see summary.json, not this verifier-pass message.')
