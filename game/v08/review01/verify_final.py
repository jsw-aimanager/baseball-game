"""Check the candidate in the raw reproduction bundle. Run separately from backside.py."""
import json
from pathlib import Path
def load(name):return json.loads(Path(name+'.json').read_text())
for f in ['play-base','exact/play-next']:
 rows=load(f)
 assert [r['distance'] for r in rows]==[8,16,28]
 for r in rows:
  assert r['returns']==1 and not r['errors'] and 'failure' not in r
 assert {'grip-cancel','grip-apply','grip-release','grip-first-step'}<={e['type'] for e in rows[0]['trace']}
for f in ['aimed-base','video-base','exact/aimed-next','exact/video-next']:
 for view,v in load(f).items():
  assert any(e['type']=='pocket-contact' for e in v['events'])==(f=='exact/aimed-next')
  assert abs(v['frames'][-4][-1]-(.225 if 'aimed' in f else .43))<1e-7
for a,b in [('bounce-base','exact/bounce-next'),('../low-evidence/stance','exact/stance-next')]:
 old,new=load(a),load(b)
 assert len(old)==len(new)
 assert all(x['samples']==y['samples'] and x['caught']==y['caught'] for x,y in zip(old,new))
for f in ['freeze-base','exact/freeze-next']:
 rows=load(f); assert len(rows)==12
 for a,b in zip(rows[::2],rows[1::2]):
  for k in ['p','v','w','q']:assert a['release'][k]==b['release'][k]
  samples={s['ms']:s['p'] for s in a['samples']}
  assert all(s['p']==samples[s['ms']] for s in b['samples'] if s['ms'] in samples)
print('Live play, video, post-release controls and fixed direction checked')
