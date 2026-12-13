import json,hashlib
from pathlib import Path
def load(f):return json.loads(Path('tmp/'+f+'.json').read_text())
r={'sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (Path('catchball-0.8.2.html'),Path('../../lab/Baseball-Aero-Lab-2.2.html'))}}
for name in ['verify_pointer_play','pick']:
 rows=load(name);assert len(rows)==2
 r[name]=[]
 for x in rows:
  assert not x.get('failure') and not x['errors'],x.get('failure')
  if name=='pick':assert x['after']['owner']=='player'
  else:assert x['returns']>0
  assert any(e['type']=='release' and e.get('side')=='player' for e in x['trace'])
  r[name].append([x.get('distance',x.get('case')),[[e['type'],e['t']] for e in x['trace'] if e['type'] in ['release','edge','catch','pickup-request','grip-apply','grip-first-step']]])
r['grip']=[[x['releaseError'],x['flightError']] for x in load('verify_phase')]
r['control']={k:load('check')[k] for k in ['sides','origin','moved','taller']}
r['lab']={k:v for k,v in load('lab').items() if k in ['angle','flow','comparison','rows']}
r['game']={k:{i:v for i,v in load(k).items() if i in ['events','returns']} for k in ['separation','recovery','first-hit']}
r['numeric']=load('compare')
Path('tmp/results.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
print('PASS')
