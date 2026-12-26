# python3 -B reduce.py in the directory containing case0.json ... case3.json
import json
out=[]
for i in range(4):
 d=json.load(open("case%d.json"%i))
 for r in d["rows"]:
  del r["trace"]
  if any(len(e)%2 for e in r["events"]):
   r["free_ms"]=0
   r["marker"]=None
   d["convergence"][-1]=None
   d["converged"]=False
  r["accepted"]=all(r["checks"].values()) and d["converged"]
 out.append(d)
print(json.dumps(out,indent=2))