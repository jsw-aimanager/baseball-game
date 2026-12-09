"""Offline Catchball acceptance runner. Only localhost serves the input HTML files."""
import argparse
import csv
import datetime
from functools import partial
import hashlib
import html
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread

HERE = Path(__file__).resolve().parent
TEST = HERE / 'tests'
sys.path.insert(0, str(TEST))
from pose_checks import self_test

def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_json(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')

def frame_stats(intervals):
    intervals = sorted(intervals)
    if not intervals:
        return {'samples':0}
    def percentile(q):
        return round(intervals[round((len(intervals)-1)*q)], 3)
    p50=percentile(.5)
    return dict(samples=len(intervals),p50_ms=p50,p95_ms=percentile(.95),p99_ms=percentile(.99),
                over_8_33ms=sum(x>8.3334 for x in intervals),
                gaps_over_1_5x_median=sum(x>p50*1.5 for x in intervals))

class QuietHTTP(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

def browser_measure(url, args):
    from playwright.sync_api import sync_playwright
    from browser_setup import browser_launch
    with sync_playwright() as pw:
        opts=browser_launch() if args.mode!='perf' else {
            k:v for k,v in browser_launch().items() if k!='args'
        }
        if args.mode=='perf':
            opts['headless']=args.headless
            opts['args']=['--enable-unsafe-swiftshader']
        with pw.chromium.launch(**opts) as browser:
            page=browser.new_page(viewport={'width':args.width,'height':args.height}, device_scale_factor=1)
            page.goto(url)
            page.wait_for_function('!!window.V06',timeout=30000)
            page.locator('#startBtn').press('Enter')
            page.evaluate('document.exitPointerLock()')
            meta=page.evaluate("""()=>{
             const c=document.getElementById('legacy3d'),gl=c.getContext('webgl2');
             const ext=gl?.getExtension('WEBGL_debug_renderer_info');
             return {renderer:ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):null,
               viewport:[innerWidth,innerHeight],dpr:devicePixelRatio,user_agent:navigator.userAgent,
               device_screen:[screen.width,screen.height],visibility:document.visibilityState};
            }""")
            meta['browser_version']=browser.version
            if args.mode=='perf':
                page.wait_for_timeout(800)
                page.evaluate("""seconds=>{
                 let first,prior;
                 const scenario=window.__catchballPerf={deltas:[],done:false,visible:true};
                 function frame(now){
                  first??=now;if(prior!==undefined)scenario.deltas.push(now-prior);prior=now;
                  scenario.visible&&=document.visibilityState==='visible';
                  if(now-first<seconds*1000)requestAnimationFrame(frame);else scenario.done=true;
                 }
                 requestAnimationFrame(frame);
                }""",args.seconds)
                for key in ('w','d','a'):
                    page.keyboard.down(key)
                    page.wait_for_timeout(max(120,int(args.seconds*160)))
                    page.keyboard.up(key)
                    page.wait_for_timeout(max(120,int(args.seconds*90)))
                page.wait_for_function('window.__catchballPerf.done',timeout=max(10000,int(args.seconds*1600)))
                sample=page.evaluate('window.__catchballPerf')
                intervals=sample['deltas']
                meta['input_profile']='ordinary W, D, A with recovery gaps'
                meta['visible_throughout']=sample['visible']
                meta['frame_time']=frame_stats(intervals)
                meta['raf_intervals_ms']=intervals
                meta['headless']=args.headless
                meta['qualified_target']=not args.headless and meta['visible_throughout'] and bool(meta['renderer']) and not any(
                    name in meta['renderer'].lower() for name in ('swiftshader','llvmpipe','software'))
                page.close()
            return meta

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('quick','full','perf'))
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--candidate',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--headless',action='store_true',help='Perf only; unqualified for real-display target')
    parser.add_argument('--width',type=int,default=1280,help='Perf and renderer probe viewport')
    parser.add_argument('--height',type=int,default=720,help='Perf and renderer probe viewport')
    parser.add_argument('--seconds',type=float,default=12,help='Per build performance sampling duration')
    args=parser.parse_args()
    args.out=args.out.resolve()
    args.out.mkdir(parents=True,exist_ok=True)
    files={k:p.resolve() for k,p in (('baseline',args.baseline),('candidate',args.candidate))}
    hashes={k:hash_file(p) for k,p in files.items()}
    checks=[]
    summary=dict(mode=args.mode,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
      os=platform.platform(),python=platform.python_version(),seed=15,hashes=hashes,checks=checks,builds={},
      tested_viewports={'roundtrip':[512,384],'input':[640,480],'motion':[384,288],
                        'renderer_or_perf':[args.width,args.height]})
    def record(name,build,status,detail=''):
        checks.append(dict(test=name,build=build,status=status,detail=detail))
        print(f'{status:12} {build:10} {name} {detail}',flush=True)
        write_json(args.out/'progress.json',summary)

    self_test()
    record('Quaternion detector sign flip / spike / invalid self-test','tool','PASS')
    sources={k:re.findall(r'<script(?:[^>]*)>(.*?)</script>',p.read_text(encoding='utf-8'),re.S)
             for k,p in files.items()}
    identical=len(sources['baseline'])>1 and sources['baseline'][:2]==sources['candidate'][:2]
    record('Embedded ball kernel and scanned seam data','both','PASS' if identical else 'FAIL','exact source match')
    with TemporaryDirectory(prefix='catchball-offline-') as tmp:
        for label,path in files.items():
            shutil.copyfile(path,Path(tmp)/f'{label}.html')
        with ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHTTP,directory=tmp)) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            for label,path in files.items():
                url=f'http://127.0.0.1:{server.server_port}/{label}.html'
                try:
                    summary['builds'][label]=browser_measure(url,args)
                    record('Browser opens the actual standalone entry',label,'PASS')
                except Exception as exc:
                    record('Browser opens the actual standalone entry',label,'FAIL',str(exc)[:450])
                if args.mode=='perf':
                    meta=summary['builds'].get(label,{})
                    stats=meta.get('frame_time',{})
                    if not meta.get('qualified_target') or not stats.get('samples'):
                        record('120 Hz display / 8.33 ms target',label,'NOT RUN',
                               'intervals diagnostic only: software, headless or unidentified')
                    else:
                        record('120 Hz display / 8.33 ms target',label,
                               'PASS' if stats['p95_ms']<=8.34 else 'FAIL',
                               f"movement requestAnimationFrame p95 {stats['p95_ms']} ms, developer target")
                    continue
                work=args.out/label
                work.mkdir(exist_ok=True)
                env=dict(os.environ,CB_TEST_HTML=str(path),CB_TEST_OUT=str(work),CB_SCREEN_VERSION='0.7.2')
                env.pop('CB_RECORD_SCREEN',None)
                cases=[('roundtrip-wall-8m','screen072.py',dict(CB_ENTRY_URL=url,CB_SCREEN_DISTANCES='8',CB_FIXED_SCREEN='0')),
                       ('ordinary-controls-8m','input072.py',dict(CB_INPUT_DISTANCES='8'))]
                if args.mode=='full':
                    cases.extend([
                        ('roundtrip-wall-16-28m','screen072.py',dict(CB_ENTRY_URL=url,CB_SCREEN_DISTANCES='16,28',CB_FIXED_SCREEN='0')),
                        ('roundtrip-fixed-16-28m','screen072.py',dict(CB_ENTRY_URL=url,CB_SCREEN_DISTANCES='16,28',CB_FIXED_SCREEN='1')),
                        ('contact-failure-shift-low-bounce-pickup-fixtures','core071.py',{})])
                for name,script,settings in cases:
                    evidence=work/name
                    evidence.mkdir(exist_ok=True)
                    log=evidence/'run.log'
                    settings=dict(settings,CB_SCREEN_OUT=str(evidence),CB_TEST_OUT=str(evidence))
                    child_env=dict(env,**settings)
                    with log.open('w',encoding='utf-8') as stream:
                        run=subprocess.run([sys.executable,str(TEST/script)],env=child_env,stdout=stream,stderr=subprocess.STDOUT)
                    report=evidence/('fixed-report.json' if settings.get('CB_FIXED_SCREEN')=='1' else 'report.json')
                    checks_by_distance=[]
                    if report.exists():
                        for row in json.loads(report.read_text(encoding='utf-8'))['rows']:
                            distance=row['distance']
                            passed=row['held'] and row['state']['returns'] and not row['errors']
                            checks_by_distance.append(str(distance)+('m OK' if passed else 'm FAIL'))
                    record(name,label,'PASS' if not run.returncode else 'FAIL',
                           (', '.join(checks_by_distance)+' ' if checks_by_distance else '')+str(log.relative_to(args.out)))
                if args.mode=='quick':
                    for name in ('roundtrip-wall-16-28m','roundtrip-fixed-16-28m',
                                 'contact-failure-shift-low-bounce-pickup-fixtures'):
                        record(name,label,'NOT RUN','full mode')
    if args.mode=='full':
        work=args.out/'paired-motion'
        work.mkdir(exist_ok=True)
        with (work/'run.log').open('w',encoding='utf-8') as stream:
            run=subprocess.run([sys.executable,str(TEST/'motion_pass0721.py'),str(files['baseline']),str(work),
                                '--candidate',str(files['candidate']),'--no-video'],stdout=stream,stderr=subprocess.STDOUT)
        record('Fixed 50 ms movement and pose sequence probe','both','PASS' if not run.returncode else 'FAIL',
               'paired-motion/motion-pass.json, motion-frames; flags are review candidates')
    else:
        record('Fixed movement / chained pose probe','both','NOT RUN','full mode')
    record('Visual review: start/stop, shifts, arm transitions, glove/hand intersections',
           'both','HUMAN','Compare evidence frames and enter a decision in the review file')
    record('Inputs and artifact hashes preserved','both','PASS' if all(hash_file(p)==hashes[k] for k,p in files.items()) else 'FAIL')
    summary['pass']=all(c['status']!='FAIL' for c in checks)
    write_json(args.out/'report.json',summary)
    with (args.out/'report.csv').open('w',encoding='utf-8-sig',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=['test','build','status','detail'])
        writer.writeheader();writer.writerows(checks)
    def esc(value): return html.escape(str(value))
    rows=''.join('<tr>'+''.join('<td>'+esc(c[k])+'</td>' for k in ('build','test','status','detail'))+'</tr>' for c in checks)
    (args.out/'report.html').write_text(
        '<meta charset="utf-8"><title>Catchball verification</title>'
        '<style>body{font:16px system-ui;margin:2rem}td,th{padding:.4rem;border-bottom:1px solid #bbb;text-align:left}</style>'
        '<h1>Catchball verification</h1><p>Automated evidence and visual review are tracked separately.</p>'
        '<p><a href="report.json">JSON</a> · <a href="report.csv">CSV</a> · <a href="review.md">Human review checklist</a></p>'
        '<table><tr><th>Build</th><th>Test</th><th>Status</th><th>Evidence</th></tr>'+rows+'</table>',encoding='utf-8')
    (args.out/'review.md').write_text(
        '# Human review\n\nEnter reviewer, device and observations.\n\n'
        '- [ ] Start/stop, weight transfer and stance foot at 1x\n'
        '- [ ] Side step leads with the outside foot\n'
        '- [ ] Forearm/hand/cuff alignment and occlusion in down-looking view\n'
        '- [ ] Ground-ball approach, plant, scoop, hold and recovery\n'
        '- [ ] Glove and grip align with ball through handover and follow-through\n'
        '- [ ] Review every flagged pose transition near its preceding and following frame\n'
        '- [ ] Verify display refresh and representative movement on target hardware\n',encoding='utf-8')
    return 0 if summary['pass'] else 1

if __name__=='__main__':
    raise SystemExit(main())
