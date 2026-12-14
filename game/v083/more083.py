from pathlib import Path
exec(Path('test083.py').read_text('utf-8-sig').split('with sync_playwright() as api:')[0])
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 results=[]
 for ver in [2,3]:
  p=page(b,ver);rel=json.loads((out/'aero.json').read_text('utf8'))['release']
  row=p.evaluate("""r=>{const params={...r.params,angularVelocity:r.w},times=[];let s;
   for(let j=0;j<9;j++){s={t:0,p:r.p,v:r.v,q:r.q,distance:0};let start=performance.now();for(let i=0;i<160;i++)s=V06.physics.flightStep(s,.002,params);times.push(performance.now()-start)}
   return {times,end:s.p}}""",rel)
  results.append(row);print(ver,row,flush=True);p.close()
 save('cpu',results)
 for model,seed in [('A',15),('B',16),('separation',17)]:
  p=page(b,3);prep(p,8,seed,"document.querySelector('#aero-model').value='"+model+"'")
  p.wait_for_function("V06.trace.some(e=>e.type==='release')")
  p.wait_for_timeout(600);p.keyboard.press('Escape');p.click('#pauseCfg')
  p.locator('summary').filter(has_text='공력 비교').click()
  p.get_by_text('직전 송구의 실밥 효과 비교',exact=True).click()
  label=p.locator('p').filter(has_text='릴리스 순간').inner_text()
  p.click('#cfgBack');p.click('#resumeBtn')
  print(model,label,flush=True)
  if p.evaluate("V06.snapshot.owner==='player'"):
   p.keyboard.down('w');p.wait_for_timeout(320);p.mouse.down();p.wait_for_timeout(400);p.mouse.up();p.wait_for_timeout(1150);p.keyboard.up('w')
  save('mode'+model,dict(label=label,trace=p.evaluate('V06.trace'),snap=p.evaluate('V06.snapshot')))
  p.close()
 b.close()