"""Local Python entry point; existing JS kernel/browser only, no AI/API service."""
from pathlib import Path
import argparse,subprocess,sys,os,json,hashlib,datetime,platform
p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');p.add_argument('--video',action='store_true');p.add_argument('--comparison-video',action='store_true');p.add_argument('--fixed-video',action='store_true');p.add_argument('--bounce-video',action='store_true');p.add_argument('--previous',type=Path);p.add_argument('--only',action='append',help='Rerun named test and reuse other recorded results only for identical HTML hash');args=p.parse_args();root=Path(__file__).resolve().parent;out=root/'evidence';out.mkdir(exist_ok=True);env=os.environ.copy()
if args.video:env['CATCHBALL_RECORD']='1'
# Prefer an existing local browser; normal Playwright installation is also supported.
results=[];jobs=[['physics.py'],['core071.py'],['analyze071.py'],['input072.py']]
if args.full:jobs += [['screen072.py'],['gait072.py'],['skin071.py'],['roll071.py'],['bias071.py'],['motion071.py'],['motion_analyze.py',str(out/'motion')]]
if args.fixed_video:jobs += [['fixed071.py'],['skin_motion071.py']]
if args.bounce_video:env['CATCHBALL_COMPARE_KIND']='bounce';env['CATCHBALL_COMPARE_ONLY']='1'
if args.comparison_video or args.bounce_video:jobs += [['compare071.py']]
html=root.parent/'캐치볼-0.7.2.html'
def html_hash():
 return hashlib.sha256(html.read_bytes()).hexdigest()
build_at_start=html_hash()
progress=out/'verification-progress.json'
def checkpoint(running=None):
 data={'sha256':build_at_start,'current_sha256':html_hash(),
       'scheduled':[j[0] for j in jobs],'running':running,'results':results}
 tmp=progress.with_suffix('.tmp')
 tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2))
 tmp.replace(progress)
prior=None
if args.only:
 prior=json.loads((out/'verification.json').read_text());current=hashlib.sha256((root.parent/'캐치볼-0.7.2.html').read_bytes()).hexdigest();assert prior['sha256']==current,'HTML changed: run full verification';assert set(args.only)<=set(j[0] for j in jobs),'selected test not in requested scope';jobs=[j for j in jobs if j[0] in args.only];results=[{**r,'reused':True} for r in prior['results'] if r['test'] not in args.only]
for job in jobs:
 if html_hash()!=build_at_start:
  checkpoint()
  raise SystemExit('HTML changed during verification; see verification-progress.json')
 checkpoint(job[0])
 r=subprocess.run([sys.executable,str(root/'tests'/job[0]),*job[1:]],env=env,capture_output=True,text=True);ok=r.returncode==0;print(('PASS ' if ok else 'FAIL ')+job[0],flush=True);results.append({'test':job[0],'pass':ok,'output':(r.stdout+r.stderr)[-8000:]})
checkpoint()
if html_hash()!=build_at_start:raise SystemExit('HTML changed during verification; see verification-progress.json')
summary={'pass':all(r['pass'] for r in results),'sha256':build_at_start,'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'os':platform.platform(),'python':sys.version,'seed':'15 for live/motion; 15,16,17 for bias; controlled initial states for core','results':results,'not_verified':['human naturalness acceptance beyond visual follower anchors','measured official multi-angle glove replica and exact leather surface contact','blind human interpretation of controlled three-version comparison','target device 120fps/input latency','blind human difficulty assessment','large-sample/C-posture bias study','dedicated licensed sidestep and deceleration clips']}
if prior:summary['retest_history']=[*prior.get('retest_history',[]),{'time_utc':prior['time_utc'],'pass':prior['pass'],'replaced_results':[r for r in prior['results'] if r['test'] in args.only]}];summary['executed_this_run']=args.only;summary['other_results_reused_for_identical_html']=True
if args.previous:
 old=json.loads(args.previous.read_text());summary['previous_comparison']={'previous_sha256':old.get('sha256'),'same_build':old.get('sha256')==summary['sha256'],'previous_pass':old.get('pass'),'current_pass':summary['pass'],'changed_tests':[x['test'] for x in results if next((y.get('pass') for y in old.get('results',[]) if y.get('test')==x['test']),None)!=x['pass']]}
(out/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print('PASS' if summary['pass'] else 'FAIL');sys.exit(0 if summary['pass'] else 1)
