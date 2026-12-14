import json,statistics as st,glob
for folder in ['perfRelease','directStart']:
 for v in ['old','rc1','rc2']:
  data=[]
  for f in sorted(glob.glob(folder+'/'+v+'-*.json')):
   a=json.load(open(f));fs=a['frames'];steps=sorted(y[0]-x[0] for x,y in zip(fs,fs[1:]))
   evt=lambda k:next(e['t'] for e in a['trace'] if e['type']==k)
   stamp=lambda k:next(x[2] for x in fs if x[3]>=evt(k))
   data.append([max(steps),steps[int(.95*len(steps))],a['paint'][0],next(x[2] for x in fs if x[5]),stamp('release')-a['click'],sum(e[2] for e in a['events'] if e[0]=='bounds'),stamp('pocket-contact')-stamp('release'),evt('pocket-contact')-evt('release')])
  if data:print(folder,v,[round(st.median(x),1) for x in zip(*data)],round(max(x[0] for x in data),1),[(round(x[6],1),x[7]) for x in data])
