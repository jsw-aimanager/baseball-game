import json,subprocess,sys,hashlib
from pathlib import Path
cases={}; summary=[]
for line in Path('cases.txt').read_text().splitlines():
 k,p,a,b=line.split()
 path=Path('v5-'+k+'.json')
 subprocess.run([sys.executable,'lock_v5.py',p,a,b,str(path)],check=True)
 d=json.loads(path.read_text());d['sha256']=hashlib.sha256(Path(p).read_bytes()).hexdigest();cases[k]=d
 report=d['contacts']; m0=max((r[4] for r in report),default=None);most=max(report,key=lambda r:r[5],default=None)
 summary.append(dict(case=k,groups=len(report),before=m0,after=most[5] if most else None,worst_frame=most[6] if most else None,violations=[r for r in report if r[5]>20],stats=d['stats']))
Path('suite-v5.json').write_text(json.dumps(cases,separators=(',',':')))
Path('summary-v5.json').write_text(json.dumps(summary,indent=2))
for s in summary:print(s['case'],s['before'],s['after'],s['worst_frame'],len(s['violations']),s['stats']['coverage'])
