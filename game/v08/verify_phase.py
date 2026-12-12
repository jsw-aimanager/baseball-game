"""Same seed, same timing, real mouse events and fixed simulation clock."""
from pathlib import Path
exec(Path(__file__).with_name('verify_contact.py').read_text().split('with sync_playwright() as api:')[0])
TEST="""
window.initPhase=()=>{
 window.__contactTest=true;
 document.getElementById('session-seed').value='15';
 document.getElementById('pitch-player-rpm').value='1500';
 start();clock=()=>sim;last=sim;readyAt=Infinity;
 ball.owner='player';ball.attachment='bare';ball.phase='held';ball.caughtAt=0;
 for(let i=0;i<500;i++)step(.002);
 gripEditor.update();
};
window.editNow=()=>gripEditor.update();
window.finishPhase=async()=>{
 prepareThrow('player',.63);
 for(let tries=0;pending.size&&tries<150;tries++)await new Promise(r=>setTimeout(r,20));
 if(pending.size)throw Error('worker');
 for(let i=0;i<1000;i++){
  if(i===135)cameraYaw+=.17;
  step(.002);
  if(ball.phase==='flight')break;
 }
 const get=type=>trace.find(e=>e.type===type);
 const local=get('grip-apply').local,hand=get('grip-release').hand;
 const expected=new T.Quaternion(...hand).multiply(new T.Quaternion(...local)).normalize().toArray();
 const r=get('release'), first=get('grip-first-step');
 const ref=BallPhysics.step({t:sim/1000,distance:0,p:r.p,v:r.v,q:expected},.002,{...r.params,ground:false,angularVelocity:r.w});
 const err=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
 const result={local,hand,release:r,first,releaseError:err(expected,r.q),flightError:err(first.q,ref.q)};
 start();result.fresh=V06.snapshot.q;return result;
};
"""
with sync_playwright() as api:
    browser=api.chromium.launch(**browser_launch())
    rows=[]
    for drag in (False,True):
        p,errors=local_page(browser,instrument(source))
        p.evaluate('initPhase()')
        p.keyboard.press('r');p.evaluate('editNow()')
        p.click('#fourGrip')
        if drag:
            box=p.locator('#gripView').bounding_box()
            x,y=box['x']+box['width']/2,box['y']+box['height']/2
            p.mouse.move(x,y);p.mouse.down()
            p.mouse.move(x+30,y,steps=5);p.mouse.move(x+30,y-36,steps=5);p.mouse.up()
        p.click('#gripApply',timeout=2000)
        row=p.evaluate('finishPhase()')
        assert not errors and row['fresh']==[0,0,0,1]
        assert max(row['flightError'],row['releaseError'])<1e-10
        rows.append(row)
        p.close()
    a,b=rows
    args.output.write_text(json.dumps(rows,indent=2))
    for key in ('p','v','w','params','t'):
        assert a['release'][key]==b['release'][key],key
    assert a['hand']==b['hand'] and a['release']['q']!=b['release']['q']
    print('PASS')
