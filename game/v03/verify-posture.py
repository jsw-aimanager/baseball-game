from pathlib import Path
from playwright.sync_api import sync_playwright
html=(Path(__file__).resolve().parent.parent/'캐치볼-0.3.html').read_text()
with sync_playwright() as api:
 browser=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-webgl'])
 p=browser.new_page(offline=True,viewport={'width':1280,'height':800})
 p.set_content(html);p.locator('#startBtn').click()
 p.mouse.move(640,790);p.wait_for_timeout(650)
 low=p.evaluate("({eyeY,lookDown,p:poseAt(clock()),xy:project(hand.x,hand.y,bodyZ)})")
 assert low['eyeY']<1.23 and 0<low['xy'][1]<800
 p.mouse.move(640,390);p.wait_for_timeout(750)
 assert p.evaluate('eyeY>1.64')
 p.keyboard.down('KeyD');p.wait_for_timeout(160);p.keyboard.up('KeyD')
 assert p.evaluate('body>.10')
 state=p.evaluate("""()=>{const now=clock();const rolls=[];
 for(const [x,y] of [[0,1.32],[0,1.94],[0,.88],[-.48,1.32],[.48,1.32],[-.36,.88]]){
 const to={x,y,look:0};inputs=[{t:now,from:to,to}];rolls.push(poseAt(now).roll)
 }
 stage='transfer';caught={zone:'pocket'};contactEvent={arrival:0};releaseAt=now;
 const camera=project(0,1.6,4);
 const displacement=[0,45,145].map(offset=>recoil(now+offset));return {rolls,displacement,camera,after:project(0,1.6,4)}
 }""")
 assert state['rolls'][2]>0 and state['rolls'][3]<0<state['rolls'][4]
 assert state['displacement'][0]==state['displacement'][2]==0 and state['displacement'][1]>0
 assert state['camera']==state['after']
 print('crouch eye, low pocket screen y, recovery, recoil',low['eyeY'],low['xy'][1],state)
 browser.close()
