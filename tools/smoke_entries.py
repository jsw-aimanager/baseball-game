"""Read-only browser smoke for canonical and historical HTML entries."""
import argparse
from pathlib import Path
import sys
from urllib.parse import quote, unquote, urlsplit
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'game/v0721/tests'))
from browser_setup import browser_launch

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--include-candidate',action='store_true')
parser.add_argument('--roundtrip',action='store_true',help='Also perform native short catch/throw on candidate')
args=parser.parse_args()
origin='http://127.0.0.1:8149/'
checks=[
 ('game/캐치볼-0.7.3.1.html','window.V06?.snapshot.readiness.mode==="automatic"'),
 ('game/v05-legacy-adapter/index.html','!!window.Legacy3DProbe && Array.isArray(window.OLB3Red)'),
 ('lab/실험실-v5.2.html','!!window.BallPhysics && !!document.querySelector("#mode option[value=human]") && !document.querySelector("#mode option[value=throw]")'),
 ('lab/실험실.html','!!window.BallPhysics && !!document.querySelector("#mode option[value=throw]")'),
]
if args.include_candidate:
    checks.append(('game/캐치볼-0.7.3.1-감사후보.html','window.V06?.snapshot.readiness.mode==="automatic" && !window.CatchReady'))

with sync_playwright() as p:
    browser=p.chromium.launch(**browser_launch())
    for entry,predicate in checks:
        page=browser.new_page(viewport={'width':570,'height':420})
        errs=[];missing=[]
        page.on('pageerror',lambda e:errs.append(str(e)))
        def resolve(route):
            parts=urlsplit(route.request.url)
            f=(root/unquote(parts.path).lstrip('/')).resolve()
            if parts.netloc!='127.0.0.1:8149' or not f.is_relative_to(root) or not f.is_file():
                missing.append(route.request.url);route.abort();return
            ct={'.js':'application/javascript','.mjs':'application/javascript','.html':'text/html; charset=utf-8'}.get(f.suffix)
            route.fulfill(path=str(f),**({'content_type':ct} if ct else {}))
        page.route('**/*',resolve)
        page.goto(origin+quote(entry))
        page.wait_for_function(predicate,timeout=12000)
        if args.roundtrip and '감사후보' in entry:
            page.locator('#cfgBtn').press('Enter')
            page.fill('#distanceNumber','8')
            page.fill('#session-seed','15')
            page.select_option('#shadow-mode','off')
            page.click('#cfgBack')
            page.mouse.move(285,210)
            page.locator('#startBtn').click()
            page.wait_for_function('!!V06.snapshot.locked',timeout=8000)
            page.evaluate('document.exitPointerLock()')
            page.wait_for_function('!V06.snapshot.locked',timeout=8000)
            page.mouse.move(285,210)
            page.wait_for_function("V06.snapshot.owner==='player' && V06.snapshot.attachment==='glove'",timeout=20000)
            page.wait_for_timeout(350)
            page.mouse.down()
            page.wait_for_timeout(850)
            page.mouse.up()
            page.wait_for_function('V06.snapshot.returns>=1',timeout=20000)
            page.keyboard.press('Escape')
            page.locator('#resumeBtn').wait_for()
            page.click('#resumeBtn')
            page.locator('#menu').wait_for(state='hidden')
            print('PASS 8m catch, hold, transfer, return, Escape and resume',flush=True)
        assert not errs,(entry,errs)
        assert not missing,(entry,missing)
        print('PASS',entry,flush=True)
        page.close()
    browser.close()
