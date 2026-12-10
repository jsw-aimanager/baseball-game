"""Run the public 8 m keyboard/mouse loop against either standalone build."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import quote

from playwright.sync_api import sync_playwright

game = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(game / "v0721/tests"))
from browser_setup import browser_launch

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("origin", help="Local HTTP server serving game/")
parser.add_argument("output", type=Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
result = {}
with sync_playwright() as api:
    browser = api.chromium.launch(**browser_launch())
    for label, version in [("baseline", "0.7.3"), ("release", "0.7.3.1")]:
        name = f"캐치볼-{version}.html"
        page = browser.new_page(viewport={"width":512,"height":384})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(args.origin.rstrip("/") + "/" + quote(name))
        page.wait_for_function("!!window.V06")
        page.locator("#cfgBtn").press("Enter")
        page.fill("#distanceNumber", "8")
        page.fill("#session-seed", "15")
        page.select_option("#shadow-mode", "off")
        page.click("#cfgBack")
        page.mouse.move(256,192)
        page.locator("#startBtn").press("Enter")
        page.wait_for_function("!!V06.snapshot.locked")
        page.evaluate("document.exitPointerLock()")
        page.wait_for_function("!V06.snapshot.locked")
        page.mouse.move(256,192)
        page.wait_for_function("V06.snapshot.owner==='player'&&V06.snapshot.attachment==='glove'", timeout=20000)
        page.screenshot(path=str(args.output/f"{label}-hold.png"))
        page.wait_for_timeout(350)
        page.mouse.down()
        page.wait_for_timeout(850)
        page.mouse.up()
        page.wait_for_function("V06.snapshot.returns>=1",timeout=20000)
        runs = page.evaluate("""() => V06.trace.filter(e=>['release','transfer','catch','edge','pocket-contact','bounce'].includes(e.type))
                  .map(({type,side,t,p,v,w})=>({type,side,t,p,v,w}))""")
        releases = [run for run in runs if run["type"]=="release"]
        assert [r["side"] for r in releases][:2]==["partner","player"], runs
        assert [r["side"] for r in runs if r["type"]=="transfer"][:2]==["partner","player"], runs
        assert not errors, errors
        page.keyboard.press("Escape")
        page.locator("#resumeBtn").wait_for()
        page.click("#resumeBtn")
        page.locator("#menu").wait_for(state="hidden")
        result[label] = {
            "sha256":hashlib.sha256((game/name).read_bytes()).hexdigest(),
            "events":runs,"partnerReceivedReturn":True,
            "returnContactDelayMs":next(r["t"] for r in runs if r["type"]=="pocket-contact" and r["side"]=="partner" and r["t"]>=releases[1]["t"])-releases[1]["t"],"pauseAndResume":True,"pageErrors":errors,
        }
        print(label,result[label],flush=True)
        page.close()
    browser.close()
(args.output/"live-8m.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
