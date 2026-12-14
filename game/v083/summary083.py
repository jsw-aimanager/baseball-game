import json,math,statistics as st,glob
from pathlib import Path
root=Path('evidence083')
read=lambda f:json.loads(Path(f).read_text(encoding='utf8'))
for f in sorted(glob.glob('evidence083/[23]-*-?.json')):
 d=read(f);r=d['frames'];r=r[max(i for i,row in enumerate(r) if i==0 or row[2]<r[i-1][2]):];events=d['trace'];dt=sorted(b[0]-a[0] for a,b in zip(r,r[1:]))
 rel=next(e['t'] for e in events if e['type']=='release');catch=next(e['t'] for e in events if e['type']=='pocket-contact')
 wall=lambda t:next(row[-1] for row in r if row[2]>=t)
 print(f, len(dt),*[round(n,2) for n in (st.mean(dt),dt[int(len(dt)*.95)],max(dt),max(x[3] for x in r)*1000,st.mean(x[1] for x in r),wall(rel)-wall(r[0][2]),wall(catch)-wall(rel),catch-rel)],d.get('stats'))
for f in glob.glob('evidence083/gait*.json'):
 a=read(f)
 for side in ['Left','Right']:
  pts=[x[2][side] for x in a]
  moves=[1000*math.dist(x['heel'],y['heel']) for x,y in zip(pts,pts[1:]) if x['stage']==y['stage']=='support' and x['anchor']==y['anchor']]
  print(f,side,len(moves),max(moves),1000*min(x['lowest'] for x in pts),min(x[3][1] for x in a))
a=read(root/'aero.json')['rows']['3']
for k,v in a.items():print(k,round(math.dist(v['p'],a['A']['p'])*1000,8),[round(math.hypot(*v['forces'][x]),6) for x in ['drag','magnus','seam']])
