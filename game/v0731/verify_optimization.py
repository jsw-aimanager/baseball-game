"""Compare audit/render-only candidate with the frozen published HTML."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

game=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(game/'v0721/tests'))
from browser_setup import browser_launch

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('report',type=Path)
p.add_argument('--candidate',type=Path,default=game/'캐치볼-0.7.3.1-감사후보.html')
opts=p.parse_args()

EXTRA="""
window.auditFreeze=()=>{
  window.__auditFixed=true;
  document.getElementById('session-seed').value='15';
  for (const who of ['player','partner']) document.getElementById('pitch-'+who+'-rpm').value='1500';
  V06.start();
  renderer.shadowMap.enabled=false;
  clock=()=>sim;last=sim;accumulator=0;readyAt=Infinity;
  const meshes=['player','partner'].flatMap(id=>[humanBodies[id].body,humanBodies[id].arms].filter(Boolean));
  const names=['position','normal','skinIndex','skinWeight','color','index'];
  const attrs=meshes.flatMap(mesh=>names.map(n=>n==='index'?mesh.geometry.index:mesh.geometry.attributes[n]));
  const asset={meshes:meshes.length,attributeBytes:[...new Set(attrs)].reduce((n,a)=>n+a.array.byteLength,0),
   distinctBuffers:new Set(attrs).size,skinBodies:meshes.map(m=>m.geometry.index.count)};
  let projections=0,resizes=0;
  const update=camera.updateProjectionMatrix.bind(camera),size=renderer.setSize.bind(renderer);
  camera.updateProjectionMatrix=(...args)=>{projections++;return update(...args)};
  renderer.setSize=(...args)=>{resizes++;return size(...args)};
  return {asset,counters:()=>[projections,resizes]};
};
window.auditMotion=(n)=>{for(let i=0;i<n;i++){step(.002);if(ticks%4===0)V06.poseHumans();}};
window.auditThrow=(side,power)=>{
  readyAt=Infinity;ball.owner=side;ball.attachment='bare';ball.phase='held';ball.heldOffset=null;
  actors[side].armTarget=null;actors[side].holdFrom=null;prepareThrow(side,power);
};
window.auditState=()=>({physics:V06.snapshot,human:['player','partner'].map(k=>humanBodies[k].metrics()),
 events:trace.filter(e=>['release','transfer','catch','edge','pocket-contact','bounce'].includes(e.type))
 .map(({type,side,t,p,v,w})=>({type,side,t,p,v,w}))});
window.auditFrames=(n)=>{for(let i=0;i<n;i++)V06.tick(sim,true)};
"""
def fixture(src):
    anchor='tick(real){const now=clock(real);'
    assert src.count(anchor)==1
    src=src.replace(anchor,'tick(real,manual){if(window.__auditFixed&&!manual)return;const now=clock(real);')
    head,tail=src.rsplit('</script>',1)
    return head+EXTRA+'</script>'+tail

def execute(browser,path):
    errs=[];outs=[]
    page=browser.new_page(viewport={'width':512,'height':384})
    page.on('pageerror',lambda e:errs.append(str(e)))
    raw=path.read_bytes()
    url="http://catchball.test/audit.html"
    def route_request(route):
        if route.request.url==url:
            route.fulfill(status=200,content_type='text/html; charset=utf-8',body=fixture(raw.decode('utf-8')))
        else:
            outs.append(route.request.url)
            route.abort()
    page.route('**/*',route_request)
    page.goto(url)
    page.wait_for_function('!!window.auditFreeze')
    mesh=page.evaluate('window.measure=auditFreeze();measure.asset')
    page.evaluate('auditFrames(1)')
    before=page.evaluate('measure.counters()')
    page.evaluate('auditFrames(12)')
    steady=page.evaluate('measure.counters()')
    page.set_viewport_size({'width':530,'height':390})
    page.evaluate('auditFrames(2)')
    resized=page.evaluate('measure.counters()')
    fov=page.locator('#fov').get_attribute('id')
    assert fov
    page.evaluate("const el=document.querySelector('#fov');el.value=60;el.dispatchEvent(new Event('input'));auditFrames(2)")
    changed=page.evaluate('measure.counters()')
    # Input events through the same page handlers, with the real clock frozen.
    page.keyboard.down('KeyW');page.evaluate('auditMotion(64)');page.keyboard.up('KeyW')
    page.evaluate('auditMotion(48)')
    page.keyboard.down('KeyC');page.evaluate('auditMotion(40)');page.keyboard.up('KeyC')
    states=[page.evaluate('auditState()')]
    page.evaluate("auditThrow('player',.63)")
    page.wait_for_function("V06.snapshot.jobs===0 && V06.snapshot.actions.player!=='preparing'",timeout=10000)
    for _ in range(8):
        page.evaluate('auditMotion(48)')
        states.append(page.evaluate('auditState()'))
    assert any(e['type']=='release' and e['side']=='player' for e in states[-1]['events'])
    assert not errs,errs
    assert not outs,outs
    page.close()
    diff=lambda a,b:[b[i]-a[i] for i in range(2)]
    return states,{'sha256':hashlib.sha256(raw).hexdigest(),**mesh,'steady12_projection_size':diff(before,steady),
                   'resize2_projection_size':diff(steady,resized),'fov2_projection_size':diff(resized,changed),
                   'framesCompared':len(states),'pageErrors':errs,'externalRequests':outs}

with sync_playwright() as api:
    browser=api.chromium.launch(**browser_launch())
    before,a=execute(browser,game/'캐치볼-0.7.3.1.html')
    after,b=execute(browser,opts.candidate)
    for i,(x,y) in enumerate(zip(before,after,strict=True)):
        for st in (x,y):st['physics'].pop('locked',None)
        if x!=y:
            print(json.dumps(dict(a=x,b=y),indent=2),file=sys.stderr)
            raise AssertionError(f'Pose/physics changed at checkpoint {i}')
    assert b['attributeBytes']<a['attributeBytes']
    assert a['steady12_projection_size']==[12,0]
    assert b['steady12_projection_size']==[0,0],b
    assert b['resize2_projection_size']==[1,1] and b['fov2_projection_size']==[1,0]
    print(json.dumps({'baseline':a,'optimized':b},indent=2))
    opts.report.write_text(json.dumps({'baseline':a,'optimized':b},indent=2)+'\n',encoding='utf-8')
    browser.close()
