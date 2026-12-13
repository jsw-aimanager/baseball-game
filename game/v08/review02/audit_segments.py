"""Supplement criteria.py. Report all differences without relabeling any case."""
import json
from pathlib import Path
def read(name):return json.loads(Path(name+'.json').read_text())
old,new=read('approach-before'),read('approach-after')
assert len(old)==len(new)==108
changed=[];late=[]
for i,(a,b) in enumerate(zip(old,new)):
 assert a['cfg']==b['cfg']
 assert len(b['samples'])>=len(a['samples'])
 for p,q in zip(a['samples'],b['samples']):
  for k in ('prev','ball','socket','normal','start','oldNormal','radius','gap','dot'):
   assert p[k]==q[k],(i,k,p[k],q[k])
 if bool(a['hit'])!=bool(b['hit']):
  assert not b['hit']
  changed.append(i)
  if not a['allRear']:
   late.append(i)
   print('Original test expected retention',i,a['cfg'])
   print([(s['ms'],round(s['from']*1000,4),round(s['to']*1000,4),round(s['gap']*1000,4)) for s in a['samples']])
 elif a['hit']:assert a['dt']==b['dt']
print('Outside: lost',len(changed),'fully behind',len(changed)-len(late),'other losses',late,'retained',sum(bool(r['hit']) for r in new))
for name,n in [('moving',7),('transition',9)]:
 old={r['name']:r for r in read(name+'-before')}
 new=read(name+'-after')
 assert len(new)==n
 for r in new:
  a=old[r['name']]
  assert a['hit']==r['hit'] and a['near']==r['near'] and a['caught']==r['caught']
  assert all(a[k]==r[k] for k in ('speed','down','shift','walk'))
 print(name,'identical',len(new))
live=read('play-after')
assert [r['distance'] for r in live]==[8,16,28]
for r in live:
 print(r['distance'],r['returns'],r.get('failure'))
 assert not r.get('errors') and not r.get('failure') and r['returns']==1
assert {'grip-cancel','grip-apply','grip-release','grip-first-step'}<={e['type'] for e in live[0]['trace']}
