import json,sys,subprocess,base64
from playwright.sync_api import sync_playwright
from pathlib import Path
out=Path('visLogs')
ff=next((Path.home()/'AppData/Local/ms-playwright').glob('ffmpeg-*/ffmpeg-win64.exe'))
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome',args=['--enable-gpu','--use-angle=d3d11'])
 p=b.new_page(offline=True);p.goto(Path('vis/game/캐치볼-0.8.3.html').resolve().as_uri());p.wait_for_function('!!window.V06')
 p.evaluate("""async()=>{
 const src=[...document.scripts].find(a=>a.textContent.includes('import * as T from')).textContent.split("import * as T from '")[1].split("'")[0];
 const T=await import(src),P=V06.physics;
 const original=V06.scene.children.find(o=>o.geometry?.parameters?.radius===P.R);
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(176,176);
 const c=new T.PerspectiveCamera(35,1,.01,5);c.position.z=.144;
 const s=new T.Scene();s.background=new T.Color(0x243237);s.add(new T.HemisphereLight(0xffffff,0xb9c0cd,2));
 const sun=new T.DirectionalLight(0xffffff,2.1);sun.position.set(-2,3,4);s.add(sun);
 const m=new T.Mesh(original.geometry,original.material);s.add(m);
 const fn=m.material.onBeforeCompile;let sh;
 m.material.onBeforeCompile=(x)=>{fn(x);sh=x};m.material.needsUpdate=true;renderer.render(s,c);
 const a=document.createElement('canvas');a.width=880;a.height=216;const g=a.getContext('2d');
 window.frameS=(idx,fps)=>{
 g.fillStyle='#192630';g.fillRect(0,0,880,216);let qlog=[];
 [0,450,2400,-2400,2400].forEach((rpm,j)=>{
 let w=[0,0,0];w[j===4?2:0]=rpm*Math.PI/30;
 const q=P.advance([0,0,0,1],w,idx/fps);qlog.push(q);
 m.quaternion.fromArray(q);
 sh.uniforms.omegaDay.value.fromArray(w).applyQuaternion(m.quaternion.clone().invert());
 sh.uniforms.spinMix.value=T.MathUtils.smoothstep(Math.hypot(...w),35,195);
 renderer.render(s,c);g.drawImage(renderer.domElement,j*176,0);
 g.fillStyle='#eee';g.textAlign='center';g.font='bold 13px system-ui';g.fillText((j===4?'GYRO ':'X  ')+rpm+' RPM',88+176*j,199)
 });return [a.toDataURL('image/jpeg',.94).split(',')[1],qlog]
 }
 }""")
 for fps in [60,120]:
  frames=[];qlog=[]
  for i in range(fps):
   data,q=p.evaluate('([i,fps])=>frameS(i,fps)',[i,fps]);frames.append(base64.b64decode(data));qlog.append(q)
  (out/f'spin{fps}.json').write_text(json.dumps(qlog));(out/f'spin{fps}.jpg').write_bytes(frames[1])
  cmd=[str(ff),'-hide_banner','-loglevel','error','-f','image2pipe','-r',str(fps),'-c:v','mjpeg','-i','pipe:0','-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','6','-b:v','4M','-y',str(out/f'spin{fps}.webm')]
  res=subprocess.run(cmd,input=b''.join(frames),capture_output=True);print(fps,res.returncode,res.stderr[:235],flush=True)
 b.close()