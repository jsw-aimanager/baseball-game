"""Check transitions at rest separately from mouse movement and game outcomes."""
from pathlib import Path
import json,math
root=Path(__file__).with_name('pointer-evidence')
def read(n):return json.loads((root/(n+'.json')).read_text())
def idle(n):
 data=read(n)
 assert not data['errors']
 last=[0,0];out=[]
 for e in data['events']:
  if e['type']=='moved':last=e['view']
  if e['type'].startswith('stationary') or e['type']=='done':
   assert e['locked']
   out.append([round(a-b,7) for a,b in zip(e['view'],last)])
 assert len(out)==7
 return out
a,b=idle('before'),idle('after')
assert all(any(row) for row in a) and not any(map(any,b))
report={'before':a,'after':b,'roundTrips':{}}
for r in read('grip-retest')+read('play')[1:]:
 assert not r['errors'] and r['returns']==1 and 'failure' not in r
 hits=[e for e in r['trace'] if e['type']=='pocket-contact']
 assert [e['side'] for e in hits]==['player','partner']
 assert all(e['distance']<.075 for e in hits)
 report['roundTrips'][r['distance']]=[round(e['distance']*1000,3) for e in hits]
 if r['distance']==8:
  checks={k:(x,y) for k,x,y,*_ in r['checks']}
  assert checks['gripCancel']==checks['open']
  assert checks['cancelMouse']==checks['resumeBtn']==checks['gripApply']==(.03,.125)
  assert math.dist(checks['aim'],(0,.0225))<1e-9
  assert {'grip-apply','grip-cancel','grip-release','grip-first-step'}<={e['type'] for e in r['trace']}
for name in ['low60','low-shift']:
 r=read(name)[0]
 report[name]=dict(caught=r['caught'],ms=r['near']['ms'],gap_mm=round(r['near']['gap']*1000,3))
assert not report['low60']['caught'] and report['low-shift']['caught']
print(json.dumps(report,indent=2))
