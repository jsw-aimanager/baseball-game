from pathlib import Path
import json,math,argparse,csv
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--previous',type=Path);a=p.parse_args()
def angle(q,r):return math.degrees(2*math.acos(min(1,abs(sum(x*y for x,y in zip(q,r))))))
def dist(p,q):return math.dist(p,q)
reports=[]
for path in sorted(a.directory.glob('*.json')):
 j=json.loads(path.read_text())
 if not isinstance(j,dict) or 'samples' not in j or 'mode' not in j:continue
 report={'mode':j['mode'],'html_sha256':j['html_sha256'],'errors':j['errors'],'release':[{**e,'speed_kmh':math.sqrt(sum(v*v for v in e['v']))*3.6} for e in j['trace'] if e['type']=='release'],'phases':{}}
 prev={}
 for s in j['samples']:
  side=s['side'];old=prev.get(side);prev[side]=s
  if not old or s['t']<=old['t']:continue
  key=side+'/'+str(s['action']);phase=report['phases'].setdefault(key,{'samples':0,'max_world_wrist_deg':0,'max_local_wrist_deg':0,'max_parent_deg':0,'max_foot_target_error_m':0,'max_planted_step_m':0,'worst_wrist':None})
  phase['samples']+=1
  world=angle(s['world']['Lhand'],old['world']['Lhand']);local=angle(s['local']['Lhand'],old['local']['Lhand']);parent=angle(s['world']['Lforearm'],old['world']['Lforearm'])
  if world>phase['max_world_wrist_deg']:phase['max_world_wrist_deg']=world;phase['worst_wrist']={'t':s['t'],'dt':s['t']-old['t'],'age':s['age'],'local_deg':local,'parent_deg':parent,'glove':s['glove']}
  if s['phase']>=.54 and old['phase']>=.54 and s['action']=='delivery' and old['action']=='delivery':
   post=angle(s['world']['Rhand'],old['world']['Rhand']);phase['max_post_release_world_throw_wrist_deg']=max(phase.get('max_post_release_world_throw_wrist_deg',0),post)
  phase['max_world_throw_wrist_deg']=max(phase.get('max_world_throw_wrist_deg',0),angle(s['world']['Rhand'],old['world']['Rhand']))
  phase['max_local_throw_wrist_deg']=max(phase.get('max_local_throw_wrist_deg',0),angle(s['local']['Rhand'],old['local']['Rhand']))
  phase['max_local_wrist_deg']=max(phase['max_local_wrist_deg'],local);phase['max_parent_deg']=max(phase['max_parent_deg'],parent)
  for foot in ['L','R']:
   f=s['feet'][foot];o=old['feet'][foot];phase['max_foot_target_error_m']=max(phase['max_foot_target_error_m'],dist(f['p'],f['target']))
   if not f['swing'] and not o['swing'] and dist(f['target'],o['target'])<1e-7:phase['max_planted_step_m']=max(phase['max_planted_step_m'],dist(f['p'],o['p']))
 reports.append(report)
(a.directory/'analysis.json').write_text(json.dumps(reports,indent=2))
for r in reports:
 print(r['mode'],[(x['side'],round(x['speed_kmh'],1)) for x in r['release']]);print({k:{n:round(v,4) if isinstance(v,float) else v for n,v in row.items() if n not in ['worst_wrist']} for k,row in r['phases'].items() if 'player/' in k or 'recover' in k})

# Numeric regressions only; these are not clinical or human naturalness thresholds.
if len(reports)==4:
 speeds={}
 for r in reports:
  e=[e for e in r['release'] if e['side']=='player'];assert len(e)==1 and e[0]['socketError']<1e-7,r['mode'];speeds[r['mode']]=e[0]['speed_kmh']
  for key,row in r['phases'].items():
   assert row['max_foot_target_error_m']<.005,(r['mode'],key,row)
   assert row['max_planted_step_m']<.001,(r['mode'],key,row)
   if key.endswith('/delivery'):assert row.get('max_post_release_world_throw_wrist_deg',0)<9,(r['mode'],key,row)
   if key.endswith('/recover'):assert row['max_local_wrist_deg']<8,(r['mode'],key,row)
 assert speeds['weak']<speeds['strong']<speeds['full'],speeds

flat=[]
for r in reports:
 for phase,row in r['phases'].items():flat.append({'mode':r['mode'],'phase':phase,'sha256':r['html_sha256'],**{k:v for k,v in row.items() if k!='worst_wrist'}})
if flat:
 columns=list(dict.fromkeys(k for row in flat for k in row))
 with (a.directory/'analysis.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(flat)
if a.previous:
 old=json.loads((a.previous/'analysis.json').read_text());delta=[]
 for r in reports:
  prev=next((x for x in old if x['mode']==r['mode']),None)
  if not prev:continue
  for phase,row in r['phases'].items():
   was=prev['phases'].get(phase)
   if was:delta.append({'mode':r['mode'],'phase':phase,'previous_sha256':prev['html_sha256'],'current_sha256':r['html_sha256'],'previous_max_local_wrist_deg':was['max_local_wrist_deg'],'current_max_local_wrist_deg':row['max_local_wrist_deg'],'delta_local_wrist_deg':row['max_local_wrist_deg']-was['max_local_wrist_deg']})
 (a.directory/'previous-comparison.json').write_text(json.dumps(delta,indent=2))
