"""Controlled rest-ball setup. Record every fixed step, with a 20fps side camera."""
from pathlib import Path
import subprocess,base64
exec(Path(__file__).with_name('probe.py').read_text().rsplit('with sync_playwright() as api:',1)[0])
TEST=TEST.replace('if(row.ms%80===0||ball.owner)samples.push(row);','''
  row.soles=['LeftFoot','RightFoot'].map(name=>arr(wp(humanBodies.partner.body.skeleton.getBoneByName(name))));
  if(row.ms%50===0 || ball.owner){
   camera.position.set(2.6,1.1,-15.6);
   camera.lookAt(0,.82,-16.2);camera.layers.set(0);camera.aspect=570/420;camera.fov=46;camera.updateProjectionMatrix();
   ballMesh.visible=partner.root.visible=true;ballMesh.position.copy(ball.p);ballMesh.quaternion.fromArray(ball.q);
   renderer.setSize(570,420,false);renderer.render(scene6,camera);
   row.jpeg=renderer.domElement.toDataURL('image/jpeg',.9).split(',')[1];
  }
  samples.push(row);''')
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());p,err=local_page(b,instrument(source));out={}
 for name in ['feet','nearback','front','behind']:
  r=p.evaluate('field',cases[name]);assert not err,err
  frames=r['samples'];f=args.output.with_name(args.output.stem+'-'+name+'.mp4')
  data=b''.join(base64.b64decode(a.pop('jpeg')) for a in frames if 'jpeg' in a)
  subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-f','mjpeg','-r','20','-i','pipe:0','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-threads','1',str(f)],input=data,check=True)
  for k in ['near','last','pickAt']:
   if r[k]:r[k].pop('jpeg',None)
  out[name]=r;args.output.write_text(json.dumps(out,separators=(',',':')))
  print(name,'total back mm',round(sum(max(0,-a['along'])*2 for a in frames),2),'back at pick mm',round(sum(max(0,-a['along'])*2 for a in frames if a['hand']),3),'last back ms',max([0]+[a['ms'] for a in frames if a['along']<-.02]),'pick',r['pickAt']['ms'],'start form',next(a['ms'] for a in frames if a['form']>.01),'speed',r['pickAt']['speed'],'gap',r['pickAt']['dist'],'contact',r['owner'],flush=True)
 b.close()
