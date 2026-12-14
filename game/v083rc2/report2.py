import glob,json,statistics as st,sys
from pathlib import Path
for folder in sys.argv[1:]:
 for v in ['old','rc1','rc2']:
  vals=[]
  for f in sorted(glob.glob(folder+'/'+v+'-*.json')):
   d=json.load(open(f));r=d['frames'];start=d['click'];ev=d['events'];t=d['trace']
   at=lambda k:next(e['t'] for e in t if e['type']==k)
   end=lambda k:next(x[2] for x in r if x[3]>=at(k))
   try:row=[r[0][2]-start,next(x[2] for x in r if x[5])-start,max(y[0]-x[0] for x,y in zip(r,r[1:])),max(x[4] for x in r)*1000,max(e[2] for e in ev if e[0]=='render'),end('pocket-contact')-end('release'),at('pocket-contact')-at('release'),start,r[0][2],max(x[2]-x[1] for x in r)]
   except StopIteration:print('Missing',f);continue
   vals.append(row);print(f,*[round(x,1) for x in row])
  if vals:print('MEDIAN',v,*[round(st.median(col),1) for col in zip(*vals)])