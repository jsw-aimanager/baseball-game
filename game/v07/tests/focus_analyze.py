from pathlib import Path
import json,math,argparse,csv
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args()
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
  phase['max_local_wrist_deg']=max(phase['max_local_wrist_deg'],local);phase['max_parent_deg']=max(phase['max_parent_deg'],parent)
  for foot in ['L','R']:
   f=s['feet'][foot];o=old['feet'][foot];phase['max_foot_target_error_m']=max(phase['max_foot_target_error_m'],dist(f['p'],f['target']))
   if not f['swing'] and not o['swing'] and dist(f['target'],o['target'])<1e-7:phase['max_planted_step_m']=max(phase['max_planted_step_m'],dist(f['p'],o['p']))
 reports.append(report)
(a.directory/'analysis.json').write_text(json.dumps(reports,indent=2))
for r in reports:
 print(r['mode'],[(x['side'],round(x['speed_kmh'],1)) for x in r['release']]);print({k:{n:round(v,4) if isinstance(v,float) else v for n,v in row.items() if n not in ['worst_wrist']} for k,row in r['phases'].items() if 'player/' in k or 'recover' in k})
