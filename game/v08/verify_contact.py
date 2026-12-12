"""Verify the candidate's actual browser contact path, not a copied formula."""
import argparse
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'v0721/tests'))
from browser_setup import browser_launch
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--candidate',type=Path,default=here/'캐치볼-0.8-포구판정-후보.html')
p.add_argument('--output',type=Path,required=True)
p.add_argument('--live',action='store_true')
p.add_argument('--live-only',action='store_true')
args=p.parse_args()
url='http://127.0.0.1:8149/catchball.html'
source=args.candidate.read_text(encoding='utf-8')

TEST="""
window.contactFixture=(kind)=>{
 window.__contactTest=true;
 start();clock=()=>sim;last=sim;accumulator=0;readyAt=Infinity;
 for(let i=0;i<20;i++)step(.002);
 // Stop before the next authored-pose tick; these obstacles deliberately
 // separate the legacy anchor from the mesh the player sees.
 while(ticks%4!==1)step(.002);
 const frame=contactFrame('player');
 const visible=frame.position.clone(), normal=frame.normal.clone();
 const away=new T.Vector3(1,0,0);
 away.addScaledVector(normal,-away.dot(normal));
 if(away.lengthSq()<.1)away.set(0,0,1).addScaledVector(normal,-normal.z);
 away.normalize();
 const hidden=visible.clone().addScaledVector(away,.5);
 player.pocket.position.copy(player.glove.worldToLocal(hidden.clone()));
 // Keep the test isolated from the live player input/animation and partner.
 let target=kind==='hidden-only'?hidden:visible;
 const incoming=kind!=='backside';
 ball.owner=null;ball.attachment=null;ball.phase='flight';ball.lastThrower='partner';
 ball.releaseTick=ticks;ball.releasedAt=sim;ball.params=settings('partner');
 ball.p.copy(target).addScaledVector(normal,incoming?.021:-.021);
 ball.prev.copy(ball.p);ball.v.copy(normal).multiplyScalar(incoming?-14:14);
 ball.w=[0,0,0];ball.q=[0,0,0,1];trace.length=0;
 const before=arr(wp(player.pocket)), shown=arr(wp(humanBodies.player.visiblePocket));
 step(.002);
 const entry=trace.find(e=>e.type==='pocket-contact');
 const owner=ball.owner;
 let heldError=null;
 if(owner==='player'){
  const pocket=contactFrame('player');
  // After the initial contact, hold is relative to the same visible socket.
  for(let i=0;i<151;i++)step(.002);
  heldError=ball.p.distanceTo(contactFrame('player').position);
 }
 return {kind,owner,source:entry?.authority||null,contact:entry?.pocket||null,
   visible:shown,hidden:before,separation:hidden.distanceTo(visible),heldError};
};
window.releaseFixture=async()=>{
 window.__contactTest=true;
 document.getElementById('session-seed').value='15';
 document.getElementById('pitch-player-rpm').value='1500';
 start();clock=()=>sim;last=sim;accumulator=0;readyAt=Infinity;
 for(let i=0;i<125;i++)step(.002);
 ball.owner='player';ball.attachment='bare';ball.heldOffset=null;ball.phase='held';
 prepareThrow('player',.63);
 const finish=finishVisiblePoseEvents;
 finishVisiblePoseEvents=side=>{
  const a=actors[side].action;
  if(side==='player'&&a?.kind==='delivery'&&!a.released&&(sim-a.at)/1000/(a.duration||.85)>=.52)
    player.grip.position.x+=.5;
  finish(side);
 };
 for(let tries=0;pending.size&&tries<50;tries++)await new Promise(r=>setTimeout(r,20));
 if(pending.size)throw new Error('Worker did not finish');
 for(let i=0;i<1000;i++){
  step(.002);
  const r=trace.find(e=>e.type==='release'&&e.side==='player');
  if(r){
   const actual=wp(humanBodies.player.visibleGrip);
   return {offset:actual.distanceTo(new T.Vector3(...r.p)),
    legacyGap:wp(player.grip).distanceTo(actual),source:r.authority,
    releasedAt:r.t,events:trace.filter(e=>e.type==='release'&&e.side==='player').length};
  }
 }
 throw new Error('Expected release missing: '+JSON.stringify(trace.slice(-5)));
};
"""

def instrument(s):
    anchor='tick(real){const now=clock(real);'
    assert s.count(anchor)==1
    s=s.replace(anchor,'tick(real){if(window.__contactTest)return;const now=clock(real);')
    head,end=s.rsplit('</script>',1)
    return head+TEST+'</script>'+end

def local_page(browser,s):
    page=browser.new_page(viewport={'width':570,'height':420})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=s) if route.request.url==url else route.abort())
    page.goto(url)
    page.wait_for_function('!!V06.humanBodies.player.visiblePocket')
    return page,errors

def live(browser):
    page,errors=local_page(browser,source)
    report={}
    page.locator('#cfgBtn').press('Enter')
    page.fill('#distanceNumber','8')
    page.fill('#session-seed','15')
    page.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500';")
    page.select_option('#shadow-mode','off')
    page.click('#cfgBack')
    page.mouse.move(285,210)
    page.locator('#startBtn').click()
    page.wait_for_function('!!V06.snapshot.locked',timeout=8000)
    page.evaluate('document.exitPointerLock()')
    page.wait_for_function('!V06.snapshot.locked',timeout=8000)
    page.mouse.move(285,210)
    try:
        page.wait_for_function("V06.snapshot.owner==='player' && V06.snapshot.attachment==='glove'",timeout=14000)
        report['playerCaught']=True
        # The return is deliberately aimed back toward the partner by real mouse input.
        yaw=page.evaluate('V06.snapshot.view.yaw')
        page.mouse.move(285-round(yaw/.003),210)
        page.wait_for_timeout(350)
        page.mouse.down();page.wait_for_timeout(850);page.mouse.up()
        page.wait_for_function('V06.snapshot.returns>=1',timeout=16000)
        report['partnerCaughtReturn']=True
        page.keyboard.press('Escape')
        page.locator('#resumeBtn').wait_for()
        page.click('#resumeBtn')
        page.locator('#menu').wait_for(state='hidden')
        report['pauseResume']=True
    except Exception as e:
        report['failure']=type(e).__name__
    events=page.evaluate("V06.trace.filter(x=>['release','catch','transfer','pocket-contact','transfer-failed','job-failed','near-hand'].includes(x.type)).slice(-25)")
    moments=page.evaluate("V06.trace.filter(x=>['release','catch','transfer','pocket-contact','transfer-failed','job-failed'].includes(x.type))")
    report.update(moments=moments,events=events,errors=errors,snapshot=page.evaluate('V06.snapshot'))
    page.close()
    return report

with sync_playwright() as api:
    browser=api.chromium.launch(**browser_launch())
    report={'contacts':[]}
    if not args.live_only:
        for expected,k in [('player','visible-only'),(None,'hidden-only'),(None,'backside')]:
            page,errors=local_page(browser,instrument(source))
            row=page.evaluate('k=>contactFixture(k)',k)
            assert not errors,errors
            assert row['owner']==expected,row
            if expected:
                assert row['source']=='visible-pocket' and row['contact']==row['visible'],row
                assert row['heldError']<1e-9,row
            report['contacts'].append(row)
            page.close()
        page,errors=local_page(browser,instrument(source))
        release=page.evaluate('releaseFixture()')
        assert not errors,errors
        assert release['source']=='visible-hand' and release['offset']<1e-9 and release['events']==1 and release['legacyGap']>.4,release
        report['release']=release
        page.close()
    if args.live or args.live_only:report['live']=live(browser)
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v if k!='live' else {k2:v2 for k2,v2 in v.items() if k2 not in ('events','snapshot','moments')} for k,v in report.items()},indent=2))
    browser.close()
    if 'live' in report:
        live_report=report['live']
        assert all(live_report.get(k) for k in ('playerCaught','partnerCaughtReturn','pauseResume')) and not live_report['errors'], live_report
