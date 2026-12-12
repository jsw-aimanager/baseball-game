"""Frozen regression criteria for the second review. Preserve original failures."""
from pathlib import Path
import json,sys
def read(name,stage):
 return json.loads(Path(f'{name}-{stage}.json').read_text())
def pair(name,n):
 a,b=[read(name,i) for i in ('before','after')]
 assert len(a)==len(b)==n,(name,len(a),len(b))
 return list(zip(a,b))
both=pair('opponents',10)
for a,b in both:
 assert (a['side'],a['kind'])==(b['side'],b['kind'])
 assert a['pass']==(a['kind']!='rear-deeper') and b['pass'],(a,b)
 assert a['travel']['from']==b['travel']['from'] and a['travel']['to']==b['travel']['to']
print('Both sides: front, rear, outbound and separated legacy socket verified')
for name,n in [('slices',160),('approach',108)]:
 rows=pair(name,n);n_bad=0
 for a,b in rows:
  assert a['cfg']==b['cfg']
  if name=='slices':
   rear=a['from'] < -1e-9 and a['to'] < -1e-9
   assert all(a[k]==b[k] for k in ('from','to','gap','radius','dot','move','turn','prev','ball','start','socket'))
  else:
   rear=a['allRear']
   assert b['samples'][0]['prev']==a['samples'][0]['prev']
   assert not(b['allRear'] and b['hit'])
  if a['hit'] and rear:
   n_bad+=1
   assert not b['hit'],(name,a['cfg'])
  else:
   assert bool(a['hit'])==bool(b['hit']),(name,a['cfg'])
   if a['hit']:assert a['dt']==b['dt'] if name=='approach' else a['tick']==b['tick']
 assert n_bad==36
 print(name,n,'backside cases removed',n_bad,'retained catches',sum(bool(b['hit']) for a,b in rows))
for name in ['moving','transition']:
 before={v['name']:v for v in read(name,'before')}
 after=read(name,'after')
 assert after
 for r in after:
  a=before[r['name']]
  assert (r['down'],r['speed'],r['shift'])==(a['down'],a['speed'],a['shift'])
  assert r['caught']==a['caught'] and r['hit']==a['hit'] and r['near']==a['near'],r['name']
 print(name,len(after),'matching direct input cases')
live=read('play','after')
assert [r['distance'] for r in live]==[8,16,28]
for r in live:
 print(r['distance'],r['returns'],r.get('failure'))
 assert not r.get('errors') and not r.get('failure') and r['returns']==1
assert {'grip-cancel','grip-apply','grip-release','grip-first-step'}<={e['type'] for e in live[0]['trace']}
