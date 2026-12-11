"""Chrome/Chromium offline replay of the bundled lab, including actual keyboard input."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parent
with sync_playwright() as p:
    chromium = p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None)
    context = chromium.new_context(offline=True, viewport={'width': 1100, 'height': 850})
    page = context.new_page()
    errors = []
    requests = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: requests.append(r.url) if r.url.startswith(('https:', 'http:')) else None)
    page.goto((root/'캐치볼-모션-3단계-판단실험실.html').as_uri())
    def is_text(selector, val):
        expect(page.locator(selector)).to_have_text(val)
    def check_ball(val):
        expect(page.locator('#ball')).to_have_attribute('visibility', val)
    def steps(n):
        for _ in range(n):
            page.locator('#step').click()
    check_ball('visible')
    steps(2)
    is_text('#mode','공 읽기')
    page.locator('#occlusion').check()
    check_ball('hidden')
    is_text('#mode','공 다시 찾기')
    page.locator('#occlusion').uncheck()
    check_ball('visible')
    is_text('#mode','공 다시 찾기')
    steps(2)
    is_text('#mode','공 읽기')
    print('PASS visible occlusion + delayed decision reacquisition')
    for _ in range(4):
        page.keyboard.press('ArrowRight')
    is_text('#turn','없음')
    for _ in range(12):
        page.keyboard.press('ArrowRight')
    check_ball('hidden')
    is_text('#turn','접지 대기')
    page.locator('#replant').check()
    is_text('#turn','발 디딤 요청')
    print('PASS keyboard look, out-of-FOV disappearance, replant gate')
    page.locator('#scene').select_option('loose')
    steps(2)
    is_text('#mode','놓친 공 찾음')
    is_text('#pick','없음') # outside offer radius until approached in fixture
    page.locator('#run').click()
    is_text('#time','1.58초')
    page.keyboard.press('KeyE')
    is_text('#mode','줍기 동작 요청')
    page.keyboard.press('KeyW')
    is_text('#pick','없음')
    is_text('#mode','놓친 공 찾음')
    print('PASS ground pickup after approach; actual E and W cancel')
    page.locator('#scene').select_option('low')
    page.locator('#run').click()
    is_text('#time','1.58초')
    check_ball('hidden')
    for _ in range(8):
        page.keyboard.press('ArrowDown')
    check_ball('visible')
    is_text('#mode','낮은 공 읽기')
    print('PASS unexpected low ball requires looking down')
    page.screenshot(path=str(root/'view-desktop.png'))
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
    page.screenshot(path=str(root/'view-mobile.png'),full_page=True)
    assert not requests, requests
    assert not errors, errors
    print('PASS mobile layout, 0 external network requests and 0 page errors')
    chromium.close()
