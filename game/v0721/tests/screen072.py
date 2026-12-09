"""Actual standalone HTML. A screen pixel cue triggers a real Shift key input.
Telemetry is read after the sequence and never supplied to the input driver.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
import base64
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(os.getenv('CB_SCREEN_OUT',str(ROOT / 'game/v072/evidence/screen')))
OUT.mkdir(parents=True, exist_ok=True)
VERSION=os.getenv('CB_SCREEN_VERSION','0.7.2')
HTML = Path(os.getenv('CB_TEST_HTML', str(ROOT / f'game/캐치볼-{VERSION}.html')))
PIXEL_CUE = r"""({minArea,assist,distance,fixed})=>{
 const view=document.getElementById('legacy3d'), copy=document.createElement('canvas');
 copy.width=512;copy.height=384;
 const ctx=copy.getContext('2d',{willReadFrequently:true});
 let armed=true,last=null,candidates=[],frames=0;window.__pixelReport={frames:0,candidates,images:[]};
 const scan=()=>{if(!armed)return;
   ctx.drawImage(view,0,0,512,384);
   const {data}=ctx.getImageData(196,84,120,203);
   if(frames%3===0&&window.__pixelReport.images.length<100&&window.__recordPixelFrames)window.__pixelReport.images.push(ctx.canvas.toDataURL("image/jpeg",.75));
   window.__pixelReport.frames=frames;
   const mask=new Uint8Array(120*203);
   for(let i=0;i<mask.length;i++){
     const k=4*i,r=data[k],g=data[k+1],b=data[k+2];
     mask[i]=r>137&&g>125&&b>105&&Math.max(r,g,b)-Math.min(r,g,b)<55;
   }
   const found=[];
   for(let i=0;i<mask.length;i++){if(!mask[i])continue;
     const q=[i];mask[i]=0;let x=0,y=0,minX=120,maxX=0,minY=203,maxY=0;
     for(let j=0;j<q.length;j++){const item=q[j],xx=item%120,yy=item/120|0;
       x+=xx;y+=yy;minX=Math.min(minX,xx);maxX=Math.max(maxX,xx);minY=Math.min(minY,yy);maxY=Math.max(maxY,yy);
       for(const n of [xx>0?item-1:-1,xx<119?item+1:-1,item-120,item+120])
         if(mask[n]){mask[n]=0;q.push(n)}
     }
     const w=maxX-minX+1,h=maxY-minY+1;
     if(q.length>=3&&q.length<500&&Math.max(w,h)/Math.min(w,h)<1.75)
       found.push({x:x/q.length+196,y:y/q.length+84,a:q.length,w,h});
   }
   const c=found.find(v=>v.a>=minArea&&v.a<=180&&v.y<280&&v.y>115&&
     (v.a>=minArea*1.5||last?.some(u=>Math.hypot(u.x-v.x,u.y-v.y)<32&&u.a<v.a*.98)));
   if(frames%3===0&&found.length)candidates.push(found.slice(0,7));
   frames++;last=found;
   if(c&&assist){armed=false;Object.assign(window.__pixelReport,{c,frames,candidates});return;}
   if(!fixed)requestAnimationFrame(scan);
 };
 window.__scanPixels=scan;
 if(!fixed)requestAnimationFrame(scan);
 return true;
}"""
def run(browser, distance):
    page=browser.new_page(viewport={'width':512,'height':384})
    errors=[]; cues=[]; fixed=os.getenv('CB_FIXED_SCREEN')=='1'
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_default_timeout(60000)
    entry=os.getenv('CB_ENTRY_URL')
    if entry:
        page.goto(entry,wait_until='domcontentloaded')
    else:
        page.set_content(HTML.read_text())
    page.wait_for_function('!!window.V06')
    page.locator('#cfgBtn').press('Enter')
    page.fill('#distanceNumber',str(distance))
    page.fill('#session-seed','15')
    if VERSION.startswith('0.7.2'):page.select_option('#shadow-mode','off')
    page.locator('#cfgBack').press('Enter')
    recording=os.getenv('CB_RECORD_SCREEN')=='1'
    if recording and not fixed: raise ValueError('CB_RECORD_SCREEN uses a simulation-time clock')
    if fixed:
        page.evaluate('''() => {
          const tick=V06.tick;
          let now=0;
          clock=()=>now;
          V06.tick=()=>{};
          window.advanceVisible=(ms,scan)=>{
            now+=ms;tick(now);
            if(scan)window.__scanPixels();
            return window.__pixelReport?.c||null;
          };
        }''')
    saved=OUT/f'{distance}m-sequence';frame_count=0
    if recording:saved.mkdir(exist_ok=True)
    def still(path):
        if fixed:
            data=page.evaluate('''()=>{
              advanceVisible(0,false);
              return document.getElementById('legacy3d').toDataURL('image/png')
            }''')
            path.write_bytes(base64.b64decode(data.split(',')[1]))
        else:
            page.screenshot(path=str(path))
    def wait(ms,scan=False):
        nonlocal frame_count
        if not fixed:
            if scan and distance!=8:
                from playwright.sync_api import TimeoutError
                try:
                    page.wait_for_function('window.__pixelReport?.c',timeout=ms,polling=10)
                except TimeoutError:
                    return
                cues.append(page.evaluate('window.__pixelReport.c'))
                page.keyboard.press('Shift')
                page.wait_for_timeout(1400)
            else:
                page.wait_for_timeout(ms)
            return
        while ms>0:
            part=min(34,ms)
            rendered=page.evaluate('''([ms,scan,record])=>{
                const cue=advanceVisible(ms,scan);
                return {cue,frame:record?document.getElementById('legacy3d').toDataURL('image/jpeg',.86):null};
            }''',[part,scan,recording])
            cue=rendered['cue']
            if recording:
                (saved/f'{frame_count:04}.jpg').write_bytes(base64.b64decode(rendered['frame'].split(',')[1]))
                frame_count+=1
            if cue and not cues:
                cues.append(cue)
                page.keyboard.press('Shift')
            ms-=part

    page.evaluate('v=>window.__recordPixelFrames=v',os.getenv('CB_CAPTURE_PIXELS')=='1')
    page.evaluate(PIXEL_CUE,{'minArea':int(os.getenv('CB_PIXEL_AREA','28')),'assist':distance!=8,'distance':distance,'fixed':fixed})
    page.mouse.move(256,192)
    page.locator('#startBtn').press('Enter')
    page.locator('#menu').wait_for(state='hidden')
    page.evaluate('document.exitPointerLock()')
    page.mouse.move(256,192)
    # At long range a short lateral step and small upward aim are manual inputs.
    if distance==28:
        page.keyboard.down('a')
        wait(65)
        page.keyboard.up('a')
        page.mouse.move(256,180)
    if VERSION=='0.7.1':
        wait(2450)
        page.keyboard.press('g')
        wait(3100,True)
    else:
        wait(5300,True)
    held=page.evaluate("V06.snapshot.owner==='player' && V06.snapshot.attachment==='glove'")
    still(OUT/f'{distance}m-hold.png')
    if held:
        # Known mouse-pixel displacement. No game coordinate or observed telemetry is used.
        page.mouse.move(264 if distance==28 else 256,{8:192,16:156,28:119}[distance])
        page.mouse.down()
        wait(850)
        page.mouse.up()
        wait(3000)
    trace=page.evaluate('V06.trace')
    state=page.evaluate('V06.snapshot')
    still(OUT/f'{distance}m-after.png')
    pixel_report=page.evaluate('window.__pixelReport || null')
    if pixel_report:
        image_files=OUT/f'{distance}m-frames';image_files.mkdir(exist_ok=True)
        for i,data in enumerate(pixel_report.pop('images',[])):
            (image_files/f'{i:03}.jpg').write_bytes(base64.b64decode(data.split(',')[1]))
    if recording:
        import subprocess
        subprocess.run(['ffmpeg','-y','-framerate','29.411765','-i',str(saved/'%04d.jpg'),
                        '-vf','fps=30','-c:v','libx264','-pix_fmt','yuv420p',
                        str(OUT/f'{distance}m-{VERSION}-1x-simulation.mp4')],
                       check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    row={'distance':distance,'held':held,'pixel_cues':cues,'trace':trace,'state':state,
         'pixel_report':pixel_report,'fixed_simulation':fixed,'entry':'loopback HTTP' if entry else 'standalone HTML bytes','errors':errors}
    page.close()
    return row

if __name__=='__main__':
    targets=[int(n) for n in os.getenv('CB_SCREEN_DISTANCES','8,16,28').split(',')]
    rows=[]
    sha256=hashlib.sha256(HTML.read_bytes()).hexdigest()
    with sync_playwright() as p:
        browser=p.chromium.launch(**browser_launch())
        for distance in targets:
            row=run(browser,distance)
            rows.append(row)
            (OUT/f'{distance}-progress.json').write_text(json.dumps({'sha256':sha256,'row':row},indent=2))
            print(distance,row['held'],row['state']['returns'],row['pixel_cues'],
                  [(e['t'],e.get('accepted'),e.get('reason')) for e in row['trace'] if e['type']=='parry'],flush=True)
        browser.close()
    (OUT/('fixed-report.json' if os.getenv('CB_FIXED_SCREEN')=='1' else 'report.json')).write_text(json.dumps({'sha256':sha256,'rows':rows},indent=2))
    assert all(r['held'] and r['state']['returns'] and not r['errors'] for r in rows)
