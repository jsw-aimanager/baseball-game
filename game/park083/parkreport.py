from pathlib import Path
import math,glob,json,zipfile
out=Path('visLogs')
for p in out.glob('*json'):
 if p.name.startswith('spin'):continue
 a=json.loads(p.read_text('utf8'));f=a['fr'];assert not a['errors']
 rel=[e for e in a['trace'] if e['type']=='release'];r=rel[0];contacts=[e for e in a['trace'] if e['type']=='pocket-contact'];s=next(x for x in f if x[9]>=0)
 if not p.name.startswith('pre') and 'miss' not in p.name and 'film' in p.name:
  assert all(row[8]==1 for row in f if row[6]<1.98 and row[5]=='flight' and abs(row[10][0])<.2)
 if p.stem.endswith('film'):
  flying=[x for x in f if x[9]>=0 and x[5]=='flight' and x[9]<contacts[0]['t']-r['t']]
  peak=max(flying,key=lambda x:x[8])
  print(p.stem,[(x[9],round(x[7],3),round(x[7]*x[8],3)) for x in [s,peak,flying[len(flying)//2],flying[-1]]],flush=True)
 if p.stem[-1] in '01':
  vals=sorted(y[0]-x[0] for x,y in zip(f,f[1:]) if x[2]>250)
  print(p.stem, [round(vals[math.ceil(len(vals)*q)-1],2) for q in [.95,.99,1]],round(max(x[3] for x in f)*1000,1))
for hz in [60,120]:
 qs=json.loads((out/('spin%d.json'%hz)).read_text())
 for k,rpm in enumerate([0,450,2400,-2400,2400]):
  j=2 if k==4 else 0
  for a,b in zip(qs,qs[1:]):
   u,v=a[k],b[k];angle=2*math.atan2(v[j]*u[3]-u[j]*v[3],v[3]*u[3]+v[j]*u[j])
   assert abs(angle-rpm*math.pi/30/hz)<1e-10
 print(hz,'signed increments OK')
for name,paths in [('park-raw',list(out.glob('*.json'))+list(out.glob('*film-near.png'))+list(out.glob('*film-release.png'))),('spin-live',[out/('park_8_full_'+k+'.webm') for k in ['minus','zero','slow','gyro']])]:
 with zipfile.ZipFile(name+'.zip','w',zipfile.ZIP_DEFLATED) as z:
  for p in paths:z.write(p)
 print(name,Path(name+'.zip').stat().st_size)