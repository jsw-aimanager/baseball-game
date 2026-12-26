# python3 -B normal.py < ../chain/case1.json  (also ../impedance/case1.json)
import sys,json,math as m,platform
L=[.05532,.02860,.02606]
def dot(a,b):return (a.conjugate()*b).real
def inspect(r):
 start=r["events"][0][-1];stop=r["events"][1][-1]
 rows=[]
 for t,y,cs,_ in r["trace"]:
  if not start<=t<=stop:continue
  c=cs[1];tip=complex(*c[7:9]);b=complex(*y[12:14]);n=(tip-b)/abs(tip-b)
  links=[l*complex(m.sin(sum(y[6:7+j])),-m.cos(sum(y[6:7+j]))) for j,l in enumerate(L)]
  v=[0.]+[dot(n,1j*sum(links[j:]))*y[9+j] for j in range(3)]+[-dot(n,complex(*y[14:16])),-dot(n,1j*n*.0366*y[17])]
  direct=dot(n,sum(1j*a*sum(y[9:10+j]) for j,a in enumerate(links))-complex(*y[14:16]))
  inv=(3000*c[1]-c[3])/.6 if c[3]>0 else None
  rows.append([t,*v,sum(v),direct,inv,c[0],c[3]])
 assert rows[0][0]==start and rows[-1][0]==stop
 def avg(R):
  duration=R[-1][0]-R[0][0]
  def mean(j,fn):
   return sum((b[0]-a[0])*(fn(a[j])+fn(b[j]))/2 for a,b in zip(R,R[1:]))/duration
  return dict(seconds=duration,signed=[mean(j,float) for j in range(1,8)],closing=[mean(j,lambda v:max(0,-v)) for j in range(1,7)],gap_delta_m=R[-1][10]-R[0][10],integration_error_m=duration*mean(7,float)-(R[-1][10]-R[0][10]))
 err=max(abs(x[7]-x[8]) for x in rows)
 forceerr=max(abs(x[7]-x[9]) for x in rows if x[9]!=None)
 assert max(err,forceerr)<1e-12
 return dict(us=r["us"],whole=avg(rows),common=avg([x for x in rows if .1-1e-10<=x[0]<=.2+1e-10]),afterDrive=avg([x for x in rows if x[0]>=.13-1e-10]),directError=err,forceError=forceerr,rows=rows)
print(json.dumps(dict(cpu=platform.machine(),runs=[inspect(r) for r in json.load(sys.stdin)["rows"]])))
