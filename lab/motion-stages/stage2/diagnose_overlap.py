"""Rigid-foot consistency lower bound on horizontal anchor errors, not a motion gate."""
import json, math
from pathlib import Path
d=json.loads(Path("suite.json").read_text())
def dist(a,b):return math.hypot(a[0]-b[0],a[2]-b[2])
for tag in ('walk','back','mixed'):
 c=d[tag];o=c['start'];print(tag)
 for side in ('Left','Right'):
  rs=[r for r in c['contacts'] if r[0]==side]; m=c['markers'][side]['base']
  for h in filter(lambda x:x[1]=='heel',rs):
   for t in filter(lambda x:x[1]=='toe',rs):
    a,b=max(h[2],t[2]),min(h[3],t[3])
    if b-a<2:continue
    desired=dist(m[0][h[2]-o],m[1][t[2]-o])
    gap,i=max((abs(dist(m[0][i-o],m[1][i-o])-desired),i) for i in range(a,b+1))
    print(side,a,b,'lower bound mm',round(gap*500,2),'frame',i)
