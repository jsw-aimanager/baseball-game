"""Validate saved observations without changing the game."""
from pathlib import Path
import json,math,csv
root=Path(__file__).with_name('low-evidence')
def read(key):return json.loads((root/(key+'.json')).read_text())
old=read('original')[0]
cases={r['name']:r for r in read('stance')+read('lower')}
assert not old['caught']
assert {k for k,r in cases.items() if r['caught']}=={'aim','shift','lower'}
for k,r in cases.items():
 n=r['near']
 assert n['radius']==.075 and n['arm']<=n['armLength']+.001
 assert n['phase']=={'bounce':'bounce','roller':'rolling'}.get(k,'flight')
 if r['caught']:assert n['gap']<.075 and n['legal']
 if k in ('far','early','shift'):
  parry=next(e for e in r['events'] if e['type']=='parry')
  assert parry['accepted']==(k=='shift')
assert cases['far']['near']['required']>cases['far']['near']['armLength']
assert not any(s['reflex'] for s in cases['aim']['samples'])
assert not any(e['type']=='ground' for e in cases['lower']['events'])
def compare(a,b,key,stop):
 ref={s['ms']:s for s in a['samples']}
 d=[math.dist(s[key],ref[s['ms']][key]) for s in b['samples'] if s['ms'] in ref and s['ms']<=stop]
 assert len(d)>40
 return max(d)
path=compare(old,cases['aim'],'p',1250)
pocket=compare(cases['neutral'],cases['shift'],'pocket',1080)
assert path<1e-8 and pocket<1e-6
print('path delta',path,'pocket delta before Shift',pocket)
for mode,rec in read('views').items():
 assert any(e['type']=='pocket-contact' for e in rec['events'])
 print(mode,len(rec['frames']))
for r in read('roundtrips'):
 assert r['returns']==1 and not r['errors'] and 'failure' not in r
 print('return',r['distance'],[e['distance'] for e in r['trace'] if e['type']=='pocket-contact'])
 if r['distance']==8:
  assert {'grip-cancel','grip-apply','grip-release','grip-first-step'}<={e['type'] for e in r['trace']}
with (root/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f,lineterminator='\n')
 writer.writerow(['case','setting_kmh','down_ms','shift_ms','phase','caught','sample_ms','ball_y_mm','pocket_y_mm','gap_mm','arm_mm','required_mm'])
 for k,r in {'original':old,**cases}.items():
  n=r['near']
  writer.writerow([k,r['speed'],r['down'],r['shift'],n['phase'],r['caught'],n['ms'],*[round(x*1000,2) for x in (n['p'][1],n['pocket'][1],n['gap'],n['arm'],n['required'])]])
