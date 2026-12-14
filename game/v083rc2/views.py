from timing import *
sensor="""()=>{
 const {camera:c,humanBodies:{player:h}}=V06;
 const a=h.arms.geometry.index.array,b=h.body.geometry.index.array,ids=new Set(a);
 const border=new Set();
 for(let i=0;i<b.length;i+=3){
  let tri=b.slice(i,i+3);if(tri.some(v=>!ids.has(v)))for(let v of tri)if(ids.has(v))border.add(v);
 }
 let cut=[...border].filter(i=>Math.abs(h.body.geometry.attributes.position.getX(i))<.30);
 const world=node=>node.getWorldPosition(c.position.clone());
 const toEye=v=>v.applyMatrix4(c.matrixWorldInverse);
 const point=v=>{let z=-v.z,q=v.applyMatrix4(c.projectionMatrix);return [z,q.x,q.y]};
 const skin=h.body.skeleton;
 const row=window.data={frames:[],edges:cut.length,near:c.near,fov:c.fov,events:[]};
 window.section='ready';let last=0;
 const orig=V06.tick;
 V06.tick=function(t){
 orig.call(this,t);const s=V06.snapshot;
 if(document.body.dataset.catchballView!=='play'||s.sim<=0||t-last<27)return;last=t;
 const vals=cut.map(i=>point(toEye(h.sampleVertex(i))));
 const inside=([z,x,y])=>Math.abs(x)<=1&&Math.abs(y)<=1&&z>=c.near;
 const wrist=world(h.leftWrist),right=world(h.body.skeleton.getBoneByName('RightHand')),chest=world(h.body.skeleton.getBoneByName('Spine2'));
 const pocket=world(h.visiblePocket);
 row.frames.push({near:c.near,bones:Array.from(skin.boneMatrices,x=>Math.round(x*1e5)/1e5),matrix:h.body.matrixWorld.toArray(),viewMatrix:c.matrixWorldInverse.toArray(),t,section,sim:s.sim,owner:s.owner,attachment:s.attachment,phase:s.actions.player,view:s.view,clipCount:vals.filter(inside).length,nearBand:vals.filter(([z,x,y])=>z>0&&z<.035&&Math.abs(x)<1&&Math.abs(y)<1).length,
 pocket:point(toEye(pocket.clone())),pocketError:pocket.distanceTo(c.position.clone().fromArray(s.stance.pocket)),wristChest:[wrist.distanceTo(chest),right.distanceTo(chest)],wrist:point(toEye(wrist)),right:point(toEye(right)),ball:point(toEye(c.position.clone().fromArray(s.p)))});
 };
}"""
def run(b,v,side):
 label=v+('-side' if side else '-fps')
 ctx=b.new_context(viewport={'width':960,'height':540},record_video_dir=str(out/'capture'),record_video_size={'width':960,'height':540})
 p=ctx.new_page();p.set_default_timeout(8000)
 p.on('pageerror',lambda e:print('ERR',e,flush=True))
 p.route('http://localhost:8108/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=(Path('game/캐치볼-0.8.3-RC2.html').read_text('utf8') if v=='release' else get(v))))
 p.goto('http://localhost:8108/');p.wait_for_function('!!window.V06')
 p.locator('#cfgBtn').press('Enter');p.fill('#distanceNumber','8');p.fill('#session-seed','15')
 p.evaluate("for(const who of ['player','partner'])document.getElementById('pitch-'+who+'-rpm').value='1500'")
 p.click('#cfgBack');p.evaluate(sensor)
 def mark(n):p.evaluate('n=>{section=n;data.events.push([n,performance.now(),V06.snapshot.sim])}',n)
 def act(name,key,ms):
  mark(name);p.keyboard.down(key);p.wait_for_timeout(ms);p.keyboard.up(key)
 def shot(n):p.screenshot(path=out/(label+'-'+n+'.png'))
 p.click('#startBtn')
 if side:p.keyboard.press('v')
 act('down','ArrowDown',1270);shot('down')
 act('walk','w',400);p.wait_for_timeout(90);p.keyboard.press('w');p.wait_for_timeout(95);act('run','w',530)
 mark('rotate');p.keyboard.down('ArrowRight');p.wait_for_timeout(635);shot('turn');p.keyboard.up('ArrowRight')
 mark('crouch');p.keyboard.down('c');p.wait_for_timeout(480);shot('crouch');p.keyboard.up('c');p.wait_for_timeout(420)
 act('deep','ArrowDown',660);act('reverse','ArrowLeft',855);shot('reverse')
 p.keyboard.press('Escape');p.click('#exitBtn');p.click('#startBtn')
 if side:p.keyboard.press('v')
 mark('receive');p.keyboard.press('r');p.wait_for_function("V06.snapshot.owner==='player'")
 mark('held');p.wait_for_timeout(380);shot('hold')
 act('lookheld','ArrowDown',830);shot('lookheld')
 act('level','ArrowUp',830);p.wait_for_timeout(350)
 mark('transfer');p.mouse.down();p.wait_for_timeout(390);p.mouse.up()
 p.wait_for_timeout(2100)
 data=p.evaluate('({...data,trace:V06.trace})')
 (out/(label+'.json')).write_text(json.dumps(data))
 ctx.close();p.video.save_as(out/(label+'.webm'))
 print(label,data['edges'],[(k,max(x['clipCount'] for x in data['frames'] if x['section']==k)) for k in set(x['section'] for x in data['frames'])],flush=True)
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 for v in sys.argv[1:]:
  for side in [False,True]:run(b,v,side)
 b.close()