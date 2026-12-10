"""Open both standalone builds in Chromium and save comparable UI evidence."""
from pathlib import Path
import argparse
import json
import sys

from playwright.sync_api import expect, sync_playwright

here = Path(__file__).resolve().parent
game = here.parent
sys.path.insert(0, str(game / "v0721" / "tests"))
from browser_setup import browser_launch

parser = argparse.ArgumentParser()
parser.add_argument("out", type=Path)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
results = {}
with sync_playwright() as api:
    browser = api.chromium.launch(**browser_launch())
    for version in ("0.7.2.1", "0.7.3"):
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.route("http{s,}://**/*", lambda route: route.abort())
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((game / f"캐치볼-{version}.html").as_uri())
        page.wait_for_function("!!window.V06")
        page.screenshot(path=str(args.out / f"{version}-start.png"))
        page.locator("#cfgBtn").press("Enter")
        page.fill("#distanceNumber", "8")
        page.locator("#distanceNumber").press("Tab")
        page.fill("#session-seed", "15")
        page.screenshot(path=str(args.out / f"{version}-settings.png"))
        if version == "0.7.3":
            page.get_by_text("개발용 공력 비교", exact=True).click()
            assert page.input_value("#aero-model") == "A"
            page.select_option("#aero-model", "B")
            page.screenshot(path=str(args.out / f"{version}-development.png"))
        page.locator("#cfgBack").press("Enter")
        page.mouse.move(640, 360)
        page.locator("#startBtn").press("Enter")
        page.wait_for_function("!!document.pointerLockElement")
        page.evaluate("document.exitPointerLock()")
        page.mouse.move(640, 360)
        try:
            page.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='partner')", timeout=12000)
        except Exception:
            print(version, page.evaluate("({trace:V06.trace.slice(-8),state:V06.snapshot.phase,msg:document.getElementById('msg').textContent})"), errors, flush=True)
            raise
        if version == "0.7.3":
            model = page.evaluate("V06.trace.find(e=>e.type==='release'&&e.side==='partner').params.aeroModel")
            assert model == "B", model
            menu = page.locator("#menu")
            assert not menu.is_visible()
            assert page.locator("#score").is_visible()
            assert "8.0 m" in page.locator("#score").inner_text()
        page.screenshot(path=str(args.out / f"{version}-play.png"))
        sample = page.evaluate("""() => new Promise(resolve=>{
          const gaps=[];let first=null,prev=null;
          function tick(ts){
            if(first===null)first=ts;
            if(prev!==null)gaps.push(ts-prev);
            prev=ts;
            if(ts-first<2200)requestAnimationFrame(tick);
            else {
              gaps.sort((a,b)=>a-b);
              resolve({samples:gaps.length,p50_ms:gaps[Math.floor(gaps.length*.5)],
                       p95_ms:gaps[Math.floor(gaps.length*.95)]});
            }
          }
          requestAnimationFrame(tick);
        })""")
        page.evaluate("document.exitPointerLock()")
        page.keyboard.press("Escape")
        page.locator("#resumeBtn").wait_for()
        if version == "0.7.3":
            page.click("#pauseCfg")
            assert page.locator("#aero-model").is_disabled()
            page.click("#cfgBack")
        page.click("#resumeBtn")
        page.wait_for_function("!!document.pointerLockElement")
        assert not page.locator("#menu").is_visible()
        assert not errors, errors
        results[version] = {"file": True, "pointerLock": True, "resume": True, "pageErrors": errors, "softwareFrames": sample}
        page.close()
    # Portrait, keyboard focus and menu scrollability against the release HTML.
    page = browser.new_page(viewport={"width": 390, "height": 640})
    page.goto((game / "캐치볼-0.7.3.html").as_uri())
    page.wait_for_function("!!window.V06")
    page.locator("#cfgBtn").press("Enter")
    page.wait_for_function("document.activeElement.id==='distanceRange'")
    assert page.evaluate("getComputedStyle(document.activeElement).outlineStyle") == "solid"
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.screenshot(path=str(args.out / "0.7.3-settings-portrait.png"))
    # Ordinary 8 m controls. Read the release trace only to verify the scoreboard.
    page = browser.new_page(viewport={"width": 512, "height": 384})
    page.set_default_timeout(15000)
    page.route("http{s,}://**/*", lambda route: route.abort())
    hud_errors = []
    page.on("pageerror", lambda error: hud_errors.append(str(error)))
    page.goto((game / "캐치볼-0.7.3.html").as_uri())
    page.wait_for_function("!!window.V06")
    readouts = page.locator("#pitch-readouts")
    fields = readouts.locator("[data-pitch-speed], [data-pitch-spin]")
    assert fields.all_text_contents() == ["—"] * 4
    page.locator("#cfgBtn").press("Enter")
    page.fill("#distanceNumber", "8")
    page.fill("#session-seed", "15")
    page.select_option("#shadow-mode", "off")
    page.click("#cfgBack")
    page.mouse.move(256, 192)
    expect(page.locator("#startBtn")).to_be_enabled()
    page.click("#startBtn")
    page.locator("#menu").wait_for(state="hidden")
    page.evaluate("document.exitPointerLock()")
    page.wait_for_function("!document.pointerLockElement")
    page.mouse.move(256, 192)
    callout = page.locator("#release-callout")
    callout.wait_for(state="visible")
    assert page.locator("#release-side").inner_text() == "상대 송구"
    page.screenshot(path=str(args.out / "0.7.3-partner-release.png"))
    page.wait_for_function("V06.snapshot.owner==='player' && V06.snapshot.attachment==='glove'")
    page.wait_for_timeout(350)
    assert readouts.locator("[aria-current=true]").get_attribute("data-pitch-side") == "partner"
    assert fields.all_text_contents()[:2] == ["—", "—"]
    page.mouse.move(256, 192)
    page.mouse.down()
    page.wait_for_timeout(850)
    page.mouse.up()
    page.wait_for_function("V06.trace.some(e=>e.type==='release'&&e.side==='player')")
    callout.wait_for(state="visible")
    assert page.locator("#release-side").inner_text() == "내 송구"
    released_speed = page.locator("#release-speed").inner_text()
    page.screenshot(path=str(args.out / "0.7.3-player-release.png"))
    page.wait_for_function("V06.snapshot.returns>=1")
    values = page.evaluate("""() => Object.fromEntries(['player','partner'].map(side=>{
      const release=V06.trace.filter(e=>e.type==='release'&&e.side===side).at(-1);
      const row=document.querySelector('[data-pitch-side='+side+']');
      return [side,{
        model:release.params.aeroModel,
        expected:[(Math.hypot(...release.v)*3.6).toFixed(1),
                  String(Math.round(Math.hypot(...release.w)*60/(2*Math.PI)))],
        actual:[row.querySelector('[data-pitch-speed]').textContent,
                row.querySelector('[data-pitch-spin]').textContent]
      }];
    }))""")
    assert all(v["expected"] == v["actual"] and v["model"] == "A" for v in values.values()), values
    assert readouts.locator("[aria-current=true]").get_attribute("data-pitch-side") == "player"
    assert released_speed == values["player"]["expected"][0]
    page.screenshot(path=str(args.out / "0.7.3-8m-scorebug.png"))
    before = fields.all_text_contents()
    page.keyboard.press("Escape")
    page.locator("#resumeBtn").wait_for()
    assert fields.all_text_contents() == before
    callout.wait_for(state="hidden",timeout=2500)
    assert fields.all_text_contents() == before
    page.click("#resumeBtn")
    page.locator("#menu").wait_for(state="hidden")
    assert fields.all_text_contents() == before
    page.evaluate("document.exitPointerLock()")
    page.keyboard.press("Escape")
    page.click("#exitBtn")
    page.locator("#startBtn").wait_for()
    page.mouse.move(256, 192)
    expect(page.locator("#startBtn")).to_be_enabled()
    page.click("#startBtn")
    page.locator("#menu").wait_for(state="hidden")
    assert fields.all_text_contents() == ["—"] * 4
    assert readouts.locator("[aria-current=true]").count() == 0
    assert not hud_errors, hud_errors
    results["scorebug_8m"] = {
        "roundTrip": True, "releases": values, "pausePreserves": True, "newSessionResets": True, "timedCallout": True,
        "pageErrors": hud_errors,
    }
    browser.close()
(args.out / "ui.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
