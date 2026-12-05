from pathlib import Path
from io import BytesIO
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parent.parent/'캐치볼-0.4.html').read_text()
colors = {'885635': .035, '65442e': .035, '986440': -.027, 'a7734c': -.027,
          'cf996f': -.075, '304940': -.16, 'd4a27b': -.17}
with sync_playwright() as api:
 for flag in ['--enable-unsafe-swiftshader','--disable-webgl']:
  b=api.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox',flag])
  page=b.new_page(offline=True,viewport={'width':800,'height':600})
  page.set_content(html)
  page.wait_for_function('queue.length===3')
  page.evaluate("""()=>{requestAnimationFrame=()=>0;document.querySelectorAll('header,aside,footer,section').forEach(n=>n.hidden=true)}""")
  page.wait_for_timeout(80)
  def shot(mode,xyz):
   camera=page.evaluate("""([mode,xyz])=>{
    g=scene;g.fillStyle='#142329';g.fillRect(0,0,w,h);
    front.clearRect(0,0,w,h);sprite.style.visibility='hidden';
    const pos=[body+xyz[0],1.65+xyz[1],bodyZ+xyz[2]],p=queue[0].p;
    const right=[body+.18,1.55];if(mode==='glove')glove(0,null,right);
    if(mode==='ball')drawBall(pos,.167,p);
    if(mode==='mix')compose(0,pos,.167,p,false,right);
    return [focal,w/2-hand.x*focal*.12,h*.47]
   }""",[mode,xyz])
   return np.array(Image.open(BytesIO(page.screenshot())).convert('RGB'),dtype=float),camera
  for fov_value,step in [(45,0),(60,.72)]:
   page.evaluate("""([angle,z])=>{fov.value=angle;resize();body=.2;bodyZ=z;hand={x:0,y:1.65};motion[0]={t:0,x:.2,z,vx:0,vz:0};const to={...hand,look:0};inputs=[{t:0,from:to,to}]}""",[fov_value,step])
   glove,_=shot('glove',[0,0,0])
   for xyz in [[0,0,.24],[0,0,.061],[0,0,0],[-.03,.065,-.036],[0,0,-.20],[-.055,-.19,-.085],[.18,-.10,-.14],[.36,0,.12]]:
    ball,(f,cx,cy)=shot('ball',xyz);mix,_=shot('mix',xyz)
    yy,xx=np.indices(glove.shape[:2]);vx=(xx+.5-cx)/f;vy=(cy-yy-.5)/f
    x,y,z=xyz;z+=.78
    a=vx*vx+vy*vy+1;dot=vx*x+vy*y+z
    disc=dot*dot-a*(x*x+y*y+z*z-.0366**2)
    near=(dot-np.sqrt(np.maximum(0,disc)))/a
    interior=(disc>0)&(ball.sum(axis=2)>330)
    samples=0
    for hexcolor,depth in colors.items():
     rgb=list(bytes.fromhex(hexcolor))
     region=interior&(np.max(abs(glove-rgb),axis=2)<2)&(abs(near-.78-depth)>.002)
     infront=near<.78+depth
     expected=np.where(infront[...,None],ball,glove)
     n=region.sum();samples+=n
     if n>15:
      ok=(np.max(abs(mix-expected),axis=2)<22)[region].mean()
      assert ok>.96,(flag,xyz,hexcolor,n,ok)
    if xyz[0]>.3:
     assert interior.sum()>100 and (abs(mix-ball).max(axis=2)[interior]<22).mean()>.99
    else: assert samples>100
   print(flag,fov_value,'eight composited pixel cases passed',flush=True)
  b.close()
