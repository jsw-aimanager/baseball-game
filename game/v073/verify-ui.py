"""Open both standalone builds in Chromium and save comparable UI evidence."""
from pathlib import Path
import argparse
import json
import sys

from playwright.sync_api import sync_playwright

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
        results[version] = {"file": True, "pointerLock": True, "resume": True, "pageErrors": errors}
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
    browser.close()
(args.out / "ui.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
