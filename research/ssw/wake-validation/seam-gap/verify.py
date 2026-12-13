"""Run next to the six result CSVs using Python 3."""
import csv
from statistics import mean
from math import isclose

def read(name):
 with open(name+'.csv',newline='') as f:
  return list(csv.DictReader(f))

def pick(job,re,s,j,mode):
 a=[r for r in read(job) if int(float(r['Re']))==re and float(r['S'])==s and int(r['seams'])==j and r['mode']==mode]
 assert len(a)==1
 return {k:float(v) for k,v in a[0].items() if k!='mode'}
targets={(2,.10):(.7,.07),(2,.15):(7.9,.17),(4,.1):(11,.16),(4,.15):(9,.17)}
for mode in ['off','on','strip']:
 errors=[]
 for (j,s),(angle,cl) in targets.items():
  p=pick('grid',140000,s,j,mode)
  q=pick('grid',144000,s,j,mode)
  errors.append((abs(p['sep_deg']-angle),abs(q['CL']-cl)))
  if mode=='on':
   assert abs(p['sep_deg']-pick('fine',140000,s,j,mode)['sep_deg'])<.1
   assert abs(q['CL']-pick('fine',144000,s,j,mode)['CL'])<.001
   f=p['gap_pct']/100
   assert isclose(f*p['sep_gap']+(1-f)*p['sep_other'],p['sep_deg'],abs_tol=1e-7)
   assert p['top_gamma_gap']<p['bottom_gamma_gap']
 print(mode,'angle and CL MAE',*map(mean,zip(*errors)))
for job in ['grid','narrow','wide','instant','upstream']:
 def change(j):
  return pick(job,140000,.15,j,'on')['sep_deg']-pick(job,140000,.1,j,'on')['sep_deg']
 print(job,'2S and 4S changes',change(2),change(4))
assert len(read('rotation'))==12
assert len(read('phase'))==360
for r in read('aoki'):
 if r['mode']=='on':
  print('Aoki',r['seams'],float(r['CL'])*.5*1.225*(150/3.6)**2*3.141592653589793*.0366**2,r['min_N'])
hits=0
for pole in ['blue','shaft']:
 for h,target in [(0.6604,(85.6675,199.5744)),(.889,(122.6771,237.7945))]:
  group=[r for r in read('holdout') if r['pole']==pole and float(r['h_mm'])==h]
  assert sorted(int(r['phase']) for r in group)==[0,90,180,270]
  xy=[mean(float(r[k]) for r in group) for k in ['dx_mm','dy_mm']]
  print(pole,h,xy)
  hits+=all(abs(x/t-1)<=.25 for x,t in zip(xy,target))
print('passes',hits)
