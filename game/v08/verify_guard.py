"""Exercise the real pointer lock path and reject a deliberately detached socket."""
from pathlib import Path
exec(Path(__file__).with_name('verify_contact.py').read_text().split('with sync_playwright() as api:')[0])
TEST="""
window.detachGrip=()=>{humanBodies.player.visibleGrip.position.x+=.25};
window.restoreGrip=()=>{humanBodies.player.visibleGrip.position.x-=.25};
"""
with sync_playwright() as api:
    browser=api.chromium.launch(**browser_launch())
    page,errors=local_page(browser,instrument(source))
    page.locator('#cfgBtn').press('Enter');page.fill('#distanceNumber','8')
    page.fill('#session-seed','15')
    page.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
    page.select_option('#shadow-mode','off');page.click('#cfgBack')
    page.mouse.move(285,210);page.click('#startBtn')
    wait=lambda s:page.wait_for_function(s,timeout=16000)
    wait("V06.snapshot.locked");page.evaluate("document.exitPointerLock()");wait("!V06.snapshot.locked")
    page.mouse.move(285,210);wait("V06.snapshot.owner==='player'")
    page.keyboard.press("Escape");page.click("#resumeBtn")
    wait("V06.snapshot.locked && V06.snapshot.owner==='player'")
    page.keyboard.press('r');wait("gripDialog.open && !V06.snapshot.locked")
    q=page.evaluate("V06.snapshot.q")
    page.click('#twoGrip');page.click('#gripCancel')
    wait("!gripDialog.open && V06.snapshot.locked")
    assert page.evaluate('V06.snapshot.q')==q
    page.evaluate("document.exitPointerLock()");wait("!V06.snapshot.locked")
    page.evaluate("detachGrip()");page.click('#editGrip')
    wait("gripDialog.open && gripApply.disabled")
    page.keyboard.press('Escape');page.evaluate('restoreGrip()')
    wait("!gripDialog.open && V06.snapshot.owner==='player'")
    assert not errors and page.evaluate('V06.snapshot.q')==q
    rows=page.evaluate("V06.trace.filter(e=>e.type==='lock'||e.type.startsWith('grip'))")
    args.output.write_text(json.dumps(rows,indent=2))
