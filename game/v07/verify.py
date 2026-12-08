"""Local/offline regression and log analysis; no model/API calls."""
from pathlib import Path
import argparse, subprocess, sys, json, hashlib, os, platform, datetime, csv, math
p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');p.add_argument('--recovery',action='store_true',help='alias for --full');p.add_argument('--video',action='store_true');p.add_argument('--compare',type=Path);p.add_argument('--focus',action='store_true',help='run detailed actual-input motion/C/Shift trials');args=p.parse_args()
root=Path(__file__).resolve().parent;out=root/'evidence';out.mkdir(exist_ok=True);env=os.environ.copy()
if args.video:env['CATCHBALL_RECORD']='1'
results=[];metrics={};html=root.parent/'캐치볼-0.7.html';sha=hashlib.sha256(html.read_bytes()).hexdigest()
def run(name,extra=()):
 r=subprocess.run([sys.executable,str(root/'tests'/name),*extra],env=env,capture_output=True,text=True)
 results.append({'test':name,'pass':r.returncode==0,'output':(r.stdout+r.stderr)[-4000:]})
 print(('PASS ' if r.returncode==0 else 'FAIL ')+name,flush=True)
 return r.returncode==0
run('physics.py');environment={'os':platform.platform(),'python':sys.version.split()[0]}
if run('cycles.py'):
 for distance in [8,16]:
  j=json.loads((out/f'cycles-{distance}m.json').read_text());environment.update(j.get('environment',{}))
  releases=[e for e in j['trace'] if e['type']=='release'];owners=[e['side'] for e in releases]
  ok=not j['errors'] and not any('failure' in c for c in j['checks']) and any(c.get('partnerCatch') for c in j['checks']) and all(e.get('socketError',1)<1e-7 for e in releases)
  ok=ok and owners==['partner','player'] and j['html_sha256']==sha and all(e.get('id')==1 for e in releases)
  results.append({'test':f'{distance}m gameplay/socket/ownership','pass':bool(ok),'checks':j['checks']})
  metrics[f'{distance}m_release_speed_kmh']=[math.sqrt(sum(v*v for v in e['v']))*3.6 for e in releases]
  metrics[f'{distance}m_socket_error_m']=max((e.get('socketError',0) for e in releases),default=None)
if args.full or args.recovery:
 if run('recover.py'):
  j=json.loads((out/'recovery.json').read_text());events=j['events'];ok=not j['errors'] and any(e.get('afterPickup',{}).get('owner')=='player' for e in events) and any(e.get('afterRethrow',{}).get('owner') is None and 'afterRethrow' in e for e in events)
  results.append({'test':'same ball recovery/rethrow','pass':ok})
 if run('glove-motion.py'):
  j=json.loads((out/'glove-review'/'motion-8m.json').read_text());valid=j['html_sha256']==sha
  results.append({'test':'motion instrumentation/current hash','pass':valid})
  for phase in ['delivery','recover',None]:
   a=[x['angle']*180/math.pi for x in j['motion'] if x.get('angle') is not None and x.get('action')==phase];metrics[f'glove_max_rotation_degrees_{phase}']=max(a,default=None)
  metrics['glove_socket_drift_m']=max((x.get('socketDrift',0) for x in j['motion']),default=None)
if args.focus:
 for suite in ['motion','low','shift']:
  directory=out/'focus'/suite
  if run('focus.py',['--suite',suite,'--out',str(directory)]):run('focus_analyze.py',[str(directory)])
skipped=['C low-ball catch versus standing miss','Shift assisted catch with margin/window sweep','three strength modes and low throw input regression','foot slip and knee direction telemetry','manual grass/ball/glove occlusion review','target device 120fps and input latency','measured real-world ball speed/flight accuracy']
if args.focus:skipped=skipped[3:]
if not(args.full or args.recovery):skipped+=['same-ball recovery/rethrow (use --full)','joint motion sampling (use --full)']
summary={'pass':all(r['pass'] for r in results),'mode':'full' if args.full or args.recovery else 'quick','timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'html_sha256':sha,'seed':15,'environment':environment,'results':results,'metrics':metrics,'not_verified':skipped,'scope':'scripted Chromium keyboard/mouse, CDP unlocked fallback; numerical measurements are not naturalness or hardware performance acceptance'}
if args.compare:
 previous=json.loads(args.compare.read_text());summary['comparison']={'previous_hash':previous.get('html_sha256'),'pass_before':previous.get('pass'),'pass_now':summary['pass'],'metrics_before':previous.get('metrics',{}),'metrics_now':metrics}
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');history=out/'runs';history.mkdir(exist_ok=True)
for f in [out/'verification.json',history/f'{stamp}.json']:f.write_text(json.dumps(summary,ensure_ascii=False,indent=2))
lines=[('PASS' if summary['pass'] else 'FAIL')+f' {summary["mode"]} / {sha}',*(('PASS ' if r['pass'] else 'FAIL ')+r['test'] for r in results),'Not verified:',*('- '+s for s in skipped)]
(out/'verification.txt').write_text('\n'.join(lines)+'\n')
with (out/'metrics.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['metric','value']);w.writerows((k,json.dumps(v)) for k,v in metrics.items())
for r in results:
 if not r['pass']:print(r)
print('PASS' if summary['pass'] else 'FAIL');print(out/'verification.json');sys.exit(0 if summary['pass'] else 1)
