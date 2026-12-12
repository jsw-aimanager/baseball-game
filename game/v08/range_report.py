"""Recompute the summary from pre-contact samples, using release-relative time."""
from pathlib import Path
import csv, json, math
root=Path(__file__).parent/'range-evidence'
def read(name):
 return json.loads((root/(name+'.json')).read_text())
def summary(r):
 n=r['near'];events=r['events']
 t=next(e['t'] for e in events if e['type']=='release')
 shift=next((e for e in events if e['type']=='parry'),None)
 hit=next((e for e in events if e['type']=='pocket-contact'),None)
 assert bool(hit)==r['caught']
 assert n['radius']==.075
 if hit:assert n['legal'] and n['gap']<n['radius']
 out=dict(distance_m=r['d'],dx=r['dx'],dy=r['dy'],live=r['live'],caught=r['caught'],
          shiftRequested_ms=r['shift'] or None,shiftActual_ms=shift['t']-t if shift else None,
          accepted=shift['accepted'] if shift else None,contact_ms=hit['t']-t if hit else None,
          sample_ms=n['ms'],gap_mm=n['gap']*1000,incoming_mps=n['dot'],armRequired_m=n['required'],armLimit_m=n['reach'])
 for k in ('view','p','pocket','normal','shoulder','wrist','target'):
  out.update({k+'_'+axis:v for axis,v in zip(('yaw','pitch') if k=='view' else 'xyz',n[k])})
 return {k:round(v,6) if isinstance(v,float) else v for k,v in out.items()}
def compare(a,b):
 assert a['d']==b['d'] and a['shift']==b['shift']
 before={r['ms']:r for r in a['samples']}
 paired=[(before[r['ms']],r) for r in b['samples'] if r['ms'] in before]
 assert len(paired)>10
 return dict(distance=a['d'],shift=a['shift'],samples=len(paired),
     maxPathDelta_m=max(math.dist(x['p'],y['p']) for x,y in paired),
     maxVelocityDelta_mps=max(math.dist(x['v'],y['v']) for x,y in paired))
allrows=[]
for name in ('before','after','original-live','aimed-live','revised-live','timed-live','shift-retest'):
 for r in read(name):allrows.append(dict(trial=name,**summary(r)))
with (root/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=allrows[0],lineterminator='\n');w.writeheader();w.writerows(allrows)
for pair in (('before','after'),):
 rows=[compare(a,b) for a,b in zip(*map(read,pair),strict=True)]
 (root/(pair[0]+'-comparison.json')).write_text(json.dumps(rows,indent=2))
 print(pair,rows)
