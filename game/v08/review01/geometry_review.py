"""Bound the effects of hip pitch and further squat using measured joint locations.
These are rigid-segment reach estimates, not animation or a candidate solver."""
import math,json,csv
from pathlib import Path
folder=Path(__file__).parent
rows=json.loads((folder/'mesh-base.json').read_text())
data=[]
for key,frames in rows.items():
 f=frames[-1]
 side='Left' if key=='e' else 'Right'
 p=lambda n:f['points'][n]['p']
 offset=[x-y for x,y in zip(f['socket'],p(side+'Hand'))]
 wrist=[x-y for x,y in zip(f['ball'],offset)]
 wrist[1]+=max(0,.005-f['skin']['glove' if key=='e' else 'right']['min'][1]+f['socket'][1]-f['ball'][1])
 arm=sum(math.dist(p(side+a),p(side+b)) for a,b in [('Arm','ForeArm'),('ForeArm','Hand')])
 thigh,shin=[math.dist(p(side+a),p(side+b)) for a,b in [('UpLeg','Leg'),('Leg','Foot')]]
 hip=p('Hips')
 # Use the opposite, less protracted shoulder reflected through the midline
 # as a conservative approximation of the starting shoulder. Report arm
 # length and the maximum 85 mm existing shoulder movement separately.
 peer=p('RightArm' if key=='e' else 'LeftArm')
 s=[-peer[0],peer[1],peer[2]]
 for deg in [0,20,30,40,45,50,55,60,65]:
  for down in [0,.04,.08,.12,.20,.30]:
   a=math.radians(-deg)
   c,t=math.cos(a),math.sin(a)
   def bend(point):
    x,y,z=[v-h for v,h in zip(point,hip)]
    return [hip[0]+x,hip[1]+y*c-z*t-down,hip[2]+y*t+z*c]
   joint=bend(p(side+'UpLeg'))
   length=math.dist(joint,p(side+'Foot'))
   knee=math.degrees(math.acos(max(-1,min(1,(thigh**2+shin**2-length**2)/(2*thigh*shin)))))
   d=math.dist(bend(s),wrist)
   data.append(dict(hand=key,extraPitch_deg=deg,extraDrop_mm=int(down*1000),wristTargetY_mm=round(wrist[1]*1000),arm_mm=round(arm*1000),shoulderWrist_mm=round(d*1000),overAfter85_mm=round((d-arm-.085)*1000),knee_deg=round(knee,1),headHeight_mm=round(bend(p('Head'))[1]*1000)))
with (folder/'geometry.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n');w.writeheader();w.writerows(data)
