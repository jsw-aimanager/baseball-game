"""Generate compact before/after evidence without changing the game gates."""
import math,csv,json,sys
from pathlib import Path
tag=sys.argv[1]
def load(name):
 p=Path(f'{name}-{tag}.json')
 return json.loads(p.read_text()) if p.is_file() else []
def save(name,rows):
 if not rows:return
 with open(f'{name}-{tag}.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader();w.writerows(rows)
def mm(x):return round(1000*x,5)
def classify(a,b):
 if a< -1e-9:return 'rear' if b< -1e-9 else 'rear-exit'
 if abs(a)<1e-9:return 'plane'
 return 'front' if b>0 else 'front-cross'
def detail(s):
 return dict(start=mm(s.get('old',s['from'])),pastOnNew=mm(s.get('fromNow',s['from'])),end=mm(s['to']),
   kind=classify(s.get('old',s['from']),s['to']),movement=mm(s['move']),turn_deg=round(math.degrees(s['turn']),4),
   dot=round(s['dot'],6),gap=mm(s.get('distance',s.get('gap'))))
rows=[]
for s in load('slices'):
 c=s['cfg']
 rows.append(dict(**c,**detail(s),hit=int(bool(s['hit'])),relativeGap=mm(s['relativeGap']),closest=mm(s['closest'])))
save('slices',rows)
print('slices',len(rows),'hits',sum(r['hit'] for r in rows))
for key in ['rear','rear-exit','plane','front','front-cross']:
 group=[r for r in rows if r['kind']==key]
 print(key,len(group),sum(r['hit'] for r in group))
for name in ['moving','transition','varied']:
 rows=[]
 for r in load(name):
  s=r['hit'] or min(r['proximity'],key=lambda v:v['distance'],default=None)
  info=detail(s) if s else {k:'' for k in ['start','pastOnNew','end','kind','movement','turn_deg','dot','gap']}
  if not s:info['gap']=mm(r['near']['gap'])
  rows.append(dict(name=r['name'],speed=r['speed'],down=r['down'],shift=r['shift'],
    mode=r.get('mode',''),change=r.get('change',''),ms=(s or r['near'])['ms'],hit=int(r['caught']),**info))
 save(name,rows)
 hits=[r for r in rows if r['hit']]
 print(name,len(rows),len(hits),min((s['start'] for s in hits),default=None),max((s['movement'] for s in hits),default=None),
   sum('rear' in s['kind'] for s in hits))
rows=[]
for name in ['live','repeat']:
 for i,r in enumerate(load(name)):
  events=[e for e in r['events'] if e['type'] in ['pointerdown','pointerup']]
  release=next((e for e in r['trace'] if e['type']=='release' and e['side']=='player'),None)
  press=round(events[-1]['ts']-events[-2]['ts'],2) if release else ''
  for side in ['player','partner']:
   s=min((e for e in r['depths'] if e['side']==side),key=lambda e:e['distance'],default=None)
   info=detail(s) if s else {k:'' for k in ['start','pastOnNew','end','kind','movement','turn_deg','dot','gap']}
   rows.append(dict(test=name,index=i,distance=r['distance'],receiver=side,hold_ms=press,
    release_mps=round(math.hypot(*release['v']),6) if release else '',hit=int(bool(s and s['hit'])),returns=r['returns'],**info))
save('roundtrips',rows)
