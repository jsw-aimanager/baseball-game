from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as api:
 b=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-webgl'])
 page=b.new_page(offline=True,viewport={'width':1280,'height':800})
 page.set_content((Path(__file__).resolve().parent.parent/'캐치볼-0.3.html').read_text())
 page.locator('#startBtn').click()
 for rising in [False,True]:
  xy=page.evaluate("""rising=>{
    let f,target,impact;
    for(let n=3;n<200;n+=4){
      f=prepare(pitchConditions(921,n));let lo=0,hi=f.end;
      for(let i=0;i<27;i++){const t=(lo+hi)/2;if(position(f,t)[2]>.105)lo=t;else hi=t}
      impact=hi;target=position(f,impact);const prev=position(f,impact-.004);
      if(target[1]>.045&&target[1]<.24&&(target[1]>prev[1])===rising)break;
    }
    active=f;stage='receive';released=false;releaseAt=clock()+850;caught=null;contactEvent=null;returnAim=null;
    let lo=-.5,hi=.5;for(let i=0;i<36;i++){
      const v=(lo+hi)/2,y=1.4-v*1.62-.46*Math.max(0,Math.min(1,(v-.08)*2.45));
      if(y>target[1]+.25)lo=v;else hi=v
    }
    window.impact=impact;return [w*(.5+target[0]/1.45),h*(.5+(lo+hi)/2)]
  }""",rising)
  page.mouse.move(*xy)
  page.wait_for_function('released&&clock()>=releaseAt+impact*1000-220')
  page.keyboard.press('Space');page.wait_for_function("stage==='held'",timeout=2500)
  label=page.evaluate('caught.label');assert label=='스쿱 포구'
  print('space key', 'rebound' if rising else 'before ground',label,flush=True)
 b.close()
