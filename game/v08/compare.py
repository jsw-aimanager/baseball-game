"""Record live renderer at normal simulation speed in both built-in views."""
from pathlib import Path
exec(Path(__file__).with_name('verify_contact.py').read_text().split('with sync_playwright() as api:')[0])
import base64
with sync_playwright() as api:
    browser=api.chromium.launch(**browser_launch())
    rows={}
    for mode in ['first','side']:
        page,errors=local_page(browser,source)
        page.locator('#cfgBtn').press('Enter')
        page.fill('#distanceNumber','8');page.fill('#session-seed','15')
        page.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
        page.select_option('#shadow-mode','off');page.click('#cfgBack')
        page.mouse.move(285,210);page.click('#startBtn')
        page.wait_for_function('V06.snapshot.locked')
        page.evaluate('document.exitPointerLock()')
        page.wait_for_function('!V06.snapshot.locked')
        page.mouse.move(285,210)
        if mode=='side':page.keyboard.press('v')
        page.evaluate("""()=>{
        const stream=document.querySelector('#legacy3d').captureStream(30);
        const recorder=window.rec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8'});
        const chunks=[];recorder.ondataavailable=e=>chunks.push(e.data);
        window.movie=new Promise(resolve=>recorder.onstop=()=>{const r=new FileReader();
        r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(new Blob(chunks))});
        window.times=[];recorder.start();function stamp(){times.push([performance.now(),V06.snapshot.sim]);if(rec.state==='recording')requestAnimationFrame(stamp)}stamp()
        }""")
        page.wait_for_function("V06.snapshot.owner==='player'",timeout=16000)
        yaw=page.evaluate('V06.snapshot.view.yaw')
        page.mouse.move(285-round(yaw/.003),210)
        page.wait_for_timeout(350);page.mouse.down();page.wait_for_timeout(850);page.mouse.up()
        page.wait_for_function('V06.snapshot.returns>=1',timeout=16000)
        page.wait_for_timeout(550)
        data=page.evaluate('()=>{rec.stop();return movie}')
        Path(mode+'.webm').write_bytes(base64.b64decode(data))
        rows[mode]=page.evaluate("({frames:times.length,first:times[0],last:times.at(-1),events:V06.trace.filter(e=>['release','catch','transfer'].includes(e.type)).map(e=>[e.t,e.type,e.side])})")
        assert not errors,errors
        page.close()
        args.output.write_text(json.dumps(rows,indent=2))
