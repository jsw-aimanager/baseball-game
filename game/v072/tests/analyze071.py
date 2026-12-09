"""Standard-library evidence checks; no simulation or model/API calls."""
from pathlib import Path
import json,math,hashlib,csv
root=Path(__file__).resolve().parents[1];out=root/'evidence';sha=hashlib.sha256((root.parent/'캐치볼-0.7.2.html').read_bytes()).hexdigest()
expected={'direct':'player','offset-none':None,'offset-shift':'player','early':None,'late':None,'far':None,'ground-player':'player','ground-partner':'partner','low-direct':'player','bounce-player':'player','bounce-partner':'partner','ground-far':None,'low-standing':None,'travel-zero':None,'window-zero':None,'pickup-glove':'player','pickup-bare':'player'};rows=[]
for mode,owner in expected.items():
 p=out/(mode+'.json');j=json.loads(p.read_text());assert j['source_sha256']==sha and j['state']['owner']==owner and not j['errors'],mode
 assert j['initial']['radius']==j['state']['contactRadius']==.075,mode
 contacts=[e for e in j['trace'] if e['type']=='pocket-contact'];row={'case':mode,'pass':True,'owner':owner,'radius':.075,'contact_distance':contacts[0]['distance'] if contacts else None}
 if mode.startswith('bounce'):assert next(e['t'] for e in j['trace'] if e['type']=='ground')<contacts[0]['t']
 if mode=='low-direct':assert not any(e['type']=='ground' for e in j['trace'])
 if mode=='offset-shift':
  event=next(e for e in j['trace'] if e['type']=='parry');assert event['accepted'];row['pocket_travel']=math.dist(event['start'],contacts[0]['pocket']);assert row['pocket_travel']>.04
  samples=[s for s in j['samples'] if s['t']%8==2];speeds=[math.dist(a['pocket'],b['pocket'])/((b['t']-a['t'])/1000) for a,b in zip(samples,samples[1:]) if b['t']>a['t'] and not b['owner']];row['max_hand_speed']=max(speeds,default=0);assert row['max_hand_speed']<2.5
  assert all(abs(s['feet']['x'])<1e-7 and abs(s['feet']['z'])<1e-7 for s in samples)
 if j.get('hold_check'):assert j['hold_check']['armDistance']<.63 and j['hold_check']['owner']=='player';row['hold_chest_distance']=j['hold_check']['armDistance']
 if mode=='direct':row['eye_peak_to_peak']=max(s['camera'][1] for s in j['samples'])-min(s['camera'][1] for s in j['samples']);assert row['eye_peak_to_peak']<.013
 rows.append(row)
report={'pass':True,'sha256':sha,'scope':'captured controlled-fixture outcomes; browser/human naturalness is separate','rows':rows};(out/'core-analysis.json').write_text(json.dumps(report,indent=2))
with (out/'core-analysis.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r}));w.writeheader();w.writerows(rows)
print(json.dumps(report,indent=2))

paired=[json.loads((out/(n+'.json')).read_text()) for n in ['low-direct','low-standing']]
assert paired[0]['initial']['p']==paired[1]['initial']['p'] and paired[0]['initial']['v']==paired[1]['initial']['v'],'paired initial ball states differ'
for mode in ['pickup-glove','pickup-bare']:
 j=json.loads((out/(mode+'.json')).read_text());assert j['state']['owner']=='player' and j['state']['attachment']==('bare' if mode=='pickup-bare' else 'glove');assert any(e['type']=='pickup-request' for e in j['trace'])
