"""Run next to the six result CSVs using Python 3."""
import csv
from statistics import mean
from math import isclose

def read(name):
 with open(name+'.csv',newline='') as f:
  return list(csv.DictReader(f))

def check(name):
 rows=read(name)
 assert len(rows)==8
 for p,q in zip(rows[::2],rows[1::2]):
  assert (p['seams'],q['seams'])==('2','4') and p['S']==q['S']
  for r in (p,q):
   assert float(r['min_B_N'])>0
   assert isclose(float(r['linear']),float(r['A'])+float(r['B'])*float(r['S'])/.2,abs_tol=2e-9)
  # Equal and opposite residuals attain the bound.
  g=sum(float(r['CL_ref'])-float(r['A']) for r in (p,q))/sum(float(r['B']) for r in (p,q))
  for r in (p,q):
   e=abs(float(r['A'])+g*float(r['B'])-float(r['CL_ref']))
   assert isclose(e,float(r['max_common_error_lower_bound']),abs_tol=3e-9)
 def mae(i,j):
  return mean(abs(float(r[i])-float(r[j])) for r in rows)
 print(name,mae('fixed','CL_ref'),mae('linear','CL_ref'),mae('sep_deg','sep_ref_deg'))
for job in ['sweep','fine','re144','re140']:
 check(job)
for x,y in zip(read('sweep'),read('fine')):
 assert abs(float(x['linear'])-float(y['linear']))<.00002
aoki=read('aoki')
assert len(aoki)==2 and float(aoki[0]['min_A_N'])>-.001
assert all(float(r['min_B_N'])>0 for r in aoki)
print('Aoki mean N',[(float(r['linear'])*.5*1.225*(150/3.6)**2*3.141592653589793*.0366**2) for r in aoki])
hits=0
for pole in ['blue','shaft']:
 for h,target in [(0.6604,(85.6675,199.5744)),(.889,(122.6771,237.7945))]:
  group=[r for r in read('holdout') if r['pole']==pole and float(r['h_mm'])==h]
  assert sorted(int(r['phase']) for r in group)==[0,90,180,270]
  xy=[mean(float(r[k]) for r in group) for k in ['dx_mm','dy_mm']]
  print(pole,h,xy)
  hits+=all(abs(x/t-1)<=.25 for x,t in zip(xy,target))
print('passes',hits)
