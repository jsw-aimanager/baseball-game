"""Browser regression for right-hand seam phase. Same CLI as verify_contact."""
from pathlib import Path
exec(Path(__file__).with_name('verify_contact.py').read_text().split('with sync_playwright() as api:')[0])
import math
def trial(browser, distance, drag):
    page,errors=local_page(browser,source)
    page.on('pageerror',lambda e:print(str(e)[:240],flush=True))
    page.locator('#cfgBtn').press('Enter')
    page.fill('#distanceNumber',str(distance))
    page.fill('#session-seed','15')
    page.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
    page.select_option('#shadow-mode','off')
    page.click('#cfgBack')
    page.mouse.move(285,210)
    page.click('#startBtn')
    page.wait_for_function('V06.snapshot.locked')
    page.keyboard.press('r')
    assert not page.locator('dialog[open]').count()
    page.evaluate('document.exitPointerLock()')
    page.wait_for_function('!V06.snapshot.locked')
    page.mouse.move(285,210)
    wait=lambda expr: page.wait_for_function(expr,timeout=9000)
    completed=False
    try:
        wait("V06.snapshot.owner==='player'")
        page.keyboard.press('r')
        wait("document.querySelector('#gripDialog').open")
        view=page.locator('#gripView')
        page.wait_for_timeout(500);view.page.screenshot(path=f'grip-{distance}.png')

        box=view.bounding_box()
        x,y=[box[k]+box[d]/2 for k,d in [('x','width'),('y','height')]]
        snapshot=lambda:page.evaluate('V06.snapshot')
        initial=snapshot()
        page.mouse.move(x,y);page.mouse.down();page.mouse.move(2,2,steps=4)
        assert snapshot()['view']==initial['view']
        page.keyboard.press('w');page.keyboard.press('Escape');page.mouse.up()
        assert not page.locator('#gripDialog').is_visible()
        assert snapshot()['q']==initial['q'] and snapshot()['owner']=='player'
        page.keyboard.press('r');wait("document.querySelector('#gripDialog').open")
        page.click('#fourGrip')
        if drag:
            page.mouse.move(x,y);page.mouse.down()
            page.mouse.move(x+39,y,steps=4);page.mouse.move(x+39,y-30,steps=4);page.mouse.up()
        page.evaluate('window.gripPos=[gripApply.getBoundingClientRect().x+gripApply.offsetWidth/2,gripApply.getBoundingClientRect().y+gripApply.offsetHeight/2]');page.click('#gripApply',timeout=3000)
        yaw=snapshot()['view']['yaw']
        box=page.evaluate('window.gripPos');page.mouse.move(box[0]-round(yaw/.003),box[1])
        page.wait_for_timeout(350)
        page.mouse.down();page.wait_for_timeout(850);page.mouse.up()
        wait("V06.trace.some(e=>e.type==='grip-release')")
        page.keyboard.press('r')
        assert not page.locator('#gripDialog').is_visible()
        wait('V06.snapshot.returns>=1')
        page.keyboard.press('Escape');page.click('#resumeBtn')
        wait('V06.snapshot.locked')
        completed=True
    except Exception as exc:
        print(str(exc)[:250],page.evaluate('V06.snapshot'),flush=True)
    events=page.evaluate("V06.trace.filter(e=>e.type.startsWith('grip')||['transfer','catch','release'].includes(e.type))")
    result=dict(completed=completed,events=events,errors=errors,returns=page.evaluate('V06.snapshot.returns'))
    page.close()
    return result
with sync_playwright() as api:
    browser=api.chromium.launch(**browser_launch())
    report={}
    for distance in (8,16,28):
        report[distance]=trial(browser,distance,True)
        args.output.write_text(json.dumps(report,indent=2))
        print(distance,report[distance]['completed'],flush=True)
    assert report[8]['completed'] and not report[8]['errors']
