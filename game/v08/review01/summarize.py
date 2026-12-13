"""Compact tables from original JSON, including misses. Run from review01."""
import csv,json,sys,math
from pathlib import Path
prefix=sys.argv[1]
def read(name):
 path=Path('exact' if prefix=='next' else '.')/(name.replace('@',prefix)+'.json')
 return json.loads(path.read_text()) if path.exists() else []
def save(name,rows):
 if not rows:return
 path=Path(prefix+'-'+name+'.csv')
 with path.open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
 print(path,len(rows))
def mm(x):return round(1000*x,2)
def dot(p,n):return sum(a*b for a,b in zip(p,n))
def signed(s,n):
 d=[a-b for a,b in zip(s['p'],n['pocket'])]
 return mm(dot(d,n['normal']))
rows=[]
for file in ['sweep','bounce-@','chest-@','preflight-@']:
 if file=='sweep' and prefix!='base':continue
 for r in read(file):
  n=r.get('near',r.get('closest'))
  a=r.get('aims',[None])[-1]
  prev=next((s for s in reversed(r['samples']) if s['ms']==n['ms']-2),None)
  rows.append(dict(test=file.replace('@',prefix),id=r.get('name',r.get('mode')),d=r.get('distance',16),
    speed=r.get('speed',60),down=r.get('down',0 if r.get('mode')=='standing' else 280),right=r.get('rightMs',0),
    shift=r.get('shift',0),caught=int(r.get('caught',r.get('owner')=='player')),phase=n['phase'],ms=n['ms'],
    aimY=mm(a['target'][1]) if a else '',spineY=mm(a['spine2'][1]) if a else '',
    gap=mm(n['gap']),ballY=mm(n['p'][1]),pocketY=mm(n['pocket'][1]),fromDepth=signed(prev,n) if prev else '',toDepth=signed(n,n)))
save('flight',rows)
rows=[]
for file in ['roll-@','@-seeds','@-timing','ground-@','live-@']:
 for r in read(file):
  events=r.get('events',[]) if 'trace' not in r else r['trace']
  start=next((e['t'] for e in events if e['type']=='release'),0)
  evt=lambda name:next((e['t']-start for e in events if e['type']==name),'')
  near=r.get('near',r.get('nearest'))
  if near is None:
   near=min([e for e in events if e['type']=='near-hand' and e['side']=='player'],key=lambda e:e['distance'],default={})
  contact=next((e for e in events if e['type']=='pocket-contact' and e['side']=='player'),{})
  rows.append(dict(test=file.replace('@',prefix),seed=r.get('seed',15),key=r['key'],c=r.get('c',r.get('crouch')),
    requested=r.get('at',''),actual=evt('pickup-request'),reject=evt('pickup-unreachable'),expiry=evt('pickup-expired'),
    cancel=evt('pickup-cancel'),x=r.get('x',''),z=r.get('z',''),speed=r.get('speed',''),phase=near.get('phase',''),
    nearest_sample=mm(near.get('gap',near.get('distance',math.nan))),contact=evt('pocket-contact'),
    gap=mm(contact['distance']) if contact else '',source=contact.get('authority',''),
    owner=r.get('owner',r.get('after',near).get('owner')) or '-',failure=r.get('failure','')))
save('pickup',rows)
rows=[]
for r in read('path-@'):
 seq=r['rows']
 step=lambda k:mm(max(math.dist(a[k],b[k]) for a,b in zip(seq,seq[1:])))
 travel=lambda k:mm(max(math.dist(a[k],seq[0][k]) for a in seq))
 floor=lambda i:mm(min(a['floor'][i] for a in seq if 'floor' in a))
 rows.append(dict(key=r['key'],mode=r['mode'],owner=seq[-1]['owner'] or '-',hand=seq[-1]['hand'] or '-',minGlove=floor(0),
   minHand=floor(1),maxLeft=travel('left'),maxRight=travel('right'),maxStepHip=step('hips'),maxStepHead=step('head'),
   maxStepBall=step('ball'),maxStepSocket=step('socket'),yawChange=max(abs(a['yaw']-seq[0]['yaw']) for a in seq)))
save('path',rows)
