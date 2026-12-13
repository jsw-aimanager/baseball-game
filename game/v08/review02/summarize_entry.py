"""Compare geometry hypotheses on captured measurements without changing a running game."""
from pathlib import Path
import json,math,csv,sys
tag=sys.argv[1]
rows=[]
def read(name):return json.loads(Path(f'{name}-{tag}.json').read_text())
for name in ['slices','approach']:
 data=read(name)
 for i,r in enumerate(data):
  s=r.get('samples',[r])[0]
  cfg=r['cfg']
  rows.append(dict(test=name,case=i,moving=cfg['moving'],depth=cfg['depth'],speed=cfg['speed'],x=cfg['slip'],y=cfg['tangent'],
    vx=cfg.get('lateral',''),initialGap=round(1000*math.dist(s['prev'],s['start']),4),initialDepth=round(1000*s['from'],4),
    endTime=r['dt'],lastStart=round(1000*r['from'],4),lastEnd=round(1000*r['to'],4),gap=round(1000*r['gap'],4),
    allRear=int(all(max(v['from'],v['to'])<-1e-9 for v in r.get('samples',[r]))),caught=int(bool(r['hit']))))
with open(f'controlled-{tag}.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
for name in ['slices','approach']:
 subset=[r for r in rows if r['test']==name]
 print(name,'total',len(subset),'caught',sum(r['caught'] for r in subset),'rear-only catches',sum(r['allRear']*r['caught'] for r in subset))
