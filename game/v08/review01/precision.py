"""Print exact flight differences, including the initial failed neutrality check."""
import json,math,sys
from pathlib import Path
def get(f):return json.loads(Path(f).read_text())
a=get('chest-base.json')
b=get(sys.argv[1])
assert len(a)==len(b)==9
for x,y in zip(a,b):
 if x['mode']=='pre':continue
 assert len(x['samples'])==len(y['samples'])
 print(x['mode'],x['distance'],math.dist(x['release']['v'],y['release']['v']),max(math.dist(i['p'],j['p']) for i,j in zip(x['samples'],y['samples'])))
assert all(x['samples']==y['samples'] for x,y in zip(a,b) if x['mode']!='pre')
