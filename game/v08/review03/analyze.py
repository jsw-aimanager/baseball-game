"""Use measured end gaps for stationary balls. Never divide by the zero-length segment."""
import math,json,csv
from pathlib import Path
rows=[]
for kind,file,count in [('static','slow-entry',30),('moving','motion-entry',12)]:
 data=json.load(open(file+'.json'));assert len(data)==count
 for v in data:
  if kind=="moving":v["mode"]="matched"
  if v['speed']==0:
   assert v['p']==v['prev']
   gap=math.dist(v['selected'],v['p'])
   assert gap==v['afterGap'] or abs(gap-v['afterGap'])<1e-10
  else:gap=v['selectedGap']
  if v['mode']=='matched':
   assert v['request']==('glove' if v['key']=='e' else 'bare')
   assert gap<v['radius']
  rows.append(dict(kind=kind,key=v['key'],mode=v['mode'],poseStep=v.get('age',480),input=v['requestedSpeed'],actual=v['speed'],request=v['request'],phase=v['phase'],socketGap=round(1000*gap,5),testedGap=round(1000*v['distance'],5),gapBefore=round(1000*v['beforeGap'],5),gapAfter=round(1000*v['afterGap'],5),relativeDot=round(v['relativeDot'],6),dot=round(v['dot'],6),eligible=v['legal'],owner=v['owner'],attachment=v['attachment']))
with open('boundary.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
decay=json.load(open('slow-entry.decay.json'))
print('first speed <=.05',next(v for v in decay if v['speed']<=.05))
print('rest',decay[-1])
for name in ['static','moving']:
 for key in ['e','q']:
  print(name,key,[(r['mode'],r['poseStep'],r['input']) for r in rows if r['kind']==name and r['key']==key and r['owner']])
