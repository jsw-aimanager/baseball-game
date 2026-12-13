import csv,json,math
from pathlib import Path
from statistics import mean
from collections import defaultdict
profile=json.loads(Path('../surface-pressure/profile.json').read_text())
data=defaultdict(dict)
for p,re,s,h,a,y in list(csv.reader(open('points.csv')))[1:]:
 data[int(re),float(s)][h,int(a)]=float(y)
assert len(data)==8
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
# Only figure 11 enters this correction. No fit to the crossover.
cal=(176,.02)
delta={k:y-base(*cal,*k) for k,y in data[cal].items()}
def pred(key,k,adjust):
 return base(*key,*k)+(delta[k] if adjust else 0)
def difference(p):
 return min(y for (h,t),y in p.items() if h=='adv')-min(y for (h,t),y in p.items() if h=='ret')
def sign(x):
 return 0 if abs(x)<=.02 else 1 if x>0 else -1
def output(path,head,values):
 with open(path,'w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(head.split())
  for r in values:w.writerow([round(v,7) if isinstance(v,float) else v for v in r])
summary=[];shoulder=[]
for key,obs in data.items():
 for mode in ['base','transfer']:
  p={k:pred(key,k,mode=='transfer') for k in obs}
  mae=mean(abs(obs[k]-p[k]) for k in obs)
  dp=difference(obs);dm=difference(p)
  summary.append([*key,mode,len(obs),mae,dp,dm,sign(dp),sign(dm),sep(*key,'ret'),sep(*key,'adv')])
  if key==cal: 
   if mode=='transfer':assert mae<1e-12
   else:
    for h in ('adv','ret'):
     for t in (75,87,90,95,100,105,110,120):
      shoulder.append([h,t,obs[h,t],p[h,t]])
for mode in ['base','transfer']:
 a=[r for r in summary if r[2]==mode and tuple(r[:2])!=cal]
 print(mode,'heldout MAE, direction incl tie',mean(r[4] for r in a),sum(r[7]==r[8] for r in a),len(a))
for h in ['ret','adv']:
 print(h,'87-95 mean Cp',mean(data[cal][h,t] for t in range(87,96)),mean(base(*cal,h,t) for t in range(87,96)))
output('scores.csv','Re_k spin mode points MAE observed_delta predicted_delta observed_sign predicted_sign effective_ret effective_adv',summary)
output('shoulder.csv','side angle observed base',shoulder)
checks=[]
for mode in ['base','transfer']:
 for band in [.01,.02,.04]:
  for swap in [False,True]:
   def label(x):return 0 if abs(x)<=band else 1 if x>0 else -1
   held=[r for r in summary if tuple(r[:2])!=cal and r[2]==mode]
   checks.append([mode,band,int(swap),sum(label(-r[5] if swap else r[5])==label(r[6]) for r in held),len(held)])
output('sensitivity.csv','mode tie_band swap_observed_labels correct n',checks)
# Separately assess incremental, fixed-spin changes relative to the calibration curve.
for re in [190,230]:
 for h in ['adv','ret']:
  def peak(s):return min(v for (side,t),v in data[re,s].items() if side==h)
  print(re,h,'suction increase',peak(.05)-peak(.1))
