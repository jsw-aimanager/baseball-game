from pathlib import Path
import json,subprocess,base64
from playwright.sync_api import sync_playwright
out=Path('visLogs')
ff=next((Path.home()/'AppData/Local/ms-playwright').glob('ffmpeg-*/ffmpeg-win64.exe'))
with sync_playwright() as api:
 b=api.chromium.launch(channel='chrome')
 p=b.new_page();p.route('http://localhost:8325/**',lambda r:r.fulfill(body='<body></body>',content_type='text/html') if r.request.url.endswith('/') else r.fulfill(path=out/r.request.url.split('/')[-1],content_type='video/webm' if r.request.url.endswith('.webm') else 'image/png'))
 p.goto('http://localhost:8325/')
 frames=[]
 for d in [8,16]:
  files=[v+'_'+str(d)+'_full_film' for v in ['pre','park']]
  offsets=[next(r[1] for r in json.loads((out/(f+'.json')).read_text('utf8'))['fr'] if r[9]>=0)/1000 for f in files]
  p.evaluate("""async ([files,t,d])=>{
   const a=document.createElement('canvas');a.width=1792;a.height=560;const g=a.getContext('2d');g.fillStyle='#101c26';g.fillRect(0,0,a.width,a.height)
   let videos=await Promise.all(files.map(async(f,i)=>{let el=document.createElement('video');el.preload='auto';el.src=URL.createObjectURL(await(await fetch(f+'.webm')).blob());el.muted=true;await new Promise(res=>el.onloadeddata=res);return el}));
   const ref=document.createElement('canvas');ref.width=160;ref.height=205;const ctx=ref.getContext('2d',{willReadFrequently:true});
   for(let j=0;j<2;j++){
    const im=new Image();im.src=files[j]+'-mid.png';await im.decode();let v=videos[j];
    function read(el){ctx.drawImage(el,560,283,160,205,0,0,160,205);return ctx.getImageData(0,0,160,205).data}
    const pixels=read(im);let best=Infinity,match=0;
    for(let k=-8;k<=22;k++){
     let sec=t[j]+(d===8?.166:.36)+k*.04;
     await new Promise(res=>{v.onseeked=res;v.currentTime=sec});
     const img=read(v);let error=0;
     for(let i=0;i<pixels.length;i+=4){error+=Math.abs(img[i]-pixels[i])+Math.abs(img[i+1]-pixels[i+1])}
     if(error<best){best=error;match=sec}
    }
    t[j]=match-(d===8?.166:.36)
   }
   window.getFrame=async sec=>{
    await Promise.all(videos.map((v,i)=>new Promise(res=>{v.onseeked=res;v.currentTime=t[i]+sec})));
    for(let i=0;i<2;i++){g.fillStyle='#101c26';g.fillRect(i*896,0,896,56);g.drawImage(videos[i],i*896,56,896,504);g.fillStyle='#fff';g.font='600 20px system-ui';g.fillText((i?'PARK   /   야외 후보':'0.8.3   /   기존 배포본')+'     '+d+' m     ·     1×',i*896+24,36)}
    return a.toDataURL('image/jpeg',.93).split(',')[1];
   }
  }""",[files,offsets,d])
  for i in range(97 if d==16 else 78):
   frame=base64.b64decode(p.evaluate('sec=>getFrame(sec)',i/25-.68));frames.append(frame)
   if i==(21 if d==8 else 26):(out/f'pair{d}.jpg').write_bytes(frame)
  print(d,len(frames),flush=True)
 b.close()
res=subprocess.run([str(ff),'-hide_banner','-loglevel','error','-f','image2pipe','-r','25','-c:v','mjpeg','-i','pipe:0','-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','6','-b:v','6M','-y',str(out/'compare.webm')],input=b''.join(frames),capture_output=True);print(res.returncode,res.stderr[:120],(out/'compare.webm').stat().st_size)