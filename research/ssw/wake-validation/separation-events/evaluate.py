import csv,json,math
from pathlib import Path
from statistics import mean
from collections import defaultdict
profile=json.loads(Path('../surface-pressure/profile.json').read_text())
def sep(re,s,h):
 w=s if h=='ret' else -s
 x=min(1,max(0,(re*(1-w)-75)/100))
 return 87+33*x*x*(3-2*x)+math.degrees(math.asin(w/1.5))
def base(re,s,h,t):
 b=sep(re,s,h)
 u=100*(t/b-1) if t<b else t-b
 k=min(26,(u+90)/5)
 i=min(25,int(k))
 assert 0<=i<=25
 B,A=[a[i]+(k-i)*(a[i+1]-a[i]) for a in profile['fit']]
 return A+B*math.sin(math.radians(t))*s/.2*(1 if h=='ret' else -1)
def difference(p):
 return min(y for (h,t),y in p.items() if h=='adv')-min(y for (h,t),y in p.items() if h=='ret')
def sign(x):
 return 0 if abs(x)<=.02 else 1 if x>0 else -1
def output(path,head,values):
 with open(path,'w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(head.split())
  for r in values:w.writerow([round(v,7) if isinstance(v,float) else v for v in r])

# Fixed-state endpoint diagnostic, not a classifier of Re*.
oil=[list(map(float,r)) for r in list(csv.reader(open('oil.csv')))[1:]]
train=oil[0][2:]
report=[]
for tu,ls0,ls,tr,ts in oil[1:]:
 obs=[ls,tr,ts]
 for mode,p in [('single',[train[1]]*3),('split',train)]:
  report.append([tu,mode,*[a-b for a,b in zip(p,obs)],mean(abs(a-b) for a,b in zip(p,obs))])
 assert ls<tr<ts and ls0<90
output('event_errors.csv','Tu_pct mode LS_err TR_err TS_err MAE',report)
for m in ['single','split']:
 print(m,mean(r[-1] for r in report if r[1]==m))
print('overlap',[(r[0],max(0,min(r[3],117)-max(r[2],108))) for r in oil])
data=defaultdict(dict)
for r,h,t,c in list(csv.reader(open('wind.csv')))[1:]:
 data[int(r)][h,int(t)]=float(c)
assert set(data)=={50,115,174}
# Pressure landmarks alone, with no claim to wall-shear zero labels.
anchor={int(r['angle']):float(r['observed'])-float(r['base']) for r in csv.DictReader(open('../smooth-pressure/shoulder.csv')) if r['side']=='adv'}
def correction(t):
 if t<=75 or t>=120:return 0
 for i,j in zip(sorted(anchor),sorted(anchor)[1:]):
  if i<=t<=j:
   a,b=(anchor[i] if i!=75 else 0),(anchor[j] if j!=120 else 0)
   return a+(b-a)*(t-i)/(j-i)
 raise ValueError(t)
scores=[]
for re,obs in data.items():
 for mode in ['base','local']:
  pred={(h,t):base(re,.28,h,t)+(correction(t) if mode=='local' and h=='adv' else 0) for h,t in obs}
  def features(p):
   return [min(v for (s,t),v in p.items() if s==h) for h in ['ret','adv']]+[difference(p)]
  def err(a,b):
   return mean(abs(obs[h,t]-pred[h,t]) for h,t in obs if h=='adv' and a<=t<=b)
  scores.append([re,mode,len(obs),*features(obs),*features(pred),err(45,125),err(87,105)])
output('wind_check.csv','Re_k mode n ret_min adv_min delta_obs pred_ret_min pred_adv_min delta_pred adv_MAE local_MAE',scores)
