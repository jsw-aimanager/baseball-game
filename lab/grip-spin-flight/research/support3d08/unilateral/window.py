# python3 -B window.py < summary.json. Complete the 8 ms window before simulated t=0 by exact free flight.
import json,math as m,sys
d=json.load(sys.stdin)
for row in d["results"]:
 t=row["events"][-1][0]-.008
 assert t<0 and .0014-.5*t>.0009
 delta=37*(-m.pi/2-m.atan2(-.038+.5*t,-2.5*t))
 row["priorFree_s"]=-t
 row["signed8_mm"]=row["signed_mm"]+delta
 row["absolute8_mm"]=row["absolute_mm"]+abs(delta)
for i,c in enumerate(d["conv"]):
 p,q=d["results"][3*i+1:3*i+3]
 c["full8_mm"]=max(abs(p[k]-q[k]) for k in ["signed8_mm","absolute8_mm"])
 c["full8check"]=c["full8_mm"]<.01 and c["spin_relative"]<.001
print(json.dumps(d,indent=2))