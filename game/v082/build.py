"""Assemble two offline clients. No build writes to the archived sources."""
from pathlib import Path
from base64 import b64encode
import hashlib,re
D=Path(__file__).resolve().parent
root=D.parents[1]
research=root/'research/ssw/02-separation-model/model'
def read(name):return (D/name).read_text(encoding='utf8')
def one(s,a,b):
 if s.count(a)!=1:raise ValueError((a[:100],s.count(a)))
 return s.replace(a,b)
def save(p,s):
 data=s.encode();p.write_bytes(data);print(p.name,len(data),hashlib.sha256(data).hexdigest())
game=read('../v08/catchball-0.8.1.html')
assert hashlib.sha256(game.encode()).hexdigest()=='75fbf6790aa1d8e43751775df1aaeb00c1bdb355d19dd10c1c823d5e760136fc'
lab=one(read('lab.in.html'),'@@evidence@@',read('evidence.html').replace('<h4>모델이',read('delft.html')+'<h4>모델이'))
old=(root/'lab/grip-spin-flight/야구공-그립-스핀-비행-실험실.html').read_text()
scripts=re.findall('<script[^>]*>(.*?)</script>',old,re.S)
for name,prefix in [('points','window.OLB3SeamData='),('hand','{"joints":'),('cover','{"points":'),('three','/**')]:
 t,=[x for x in scripts if x.startswith(prefix)]
 if name=='three':t=t[:1318214]
 if name=='points':assert t in game
 lab=one(lab,'@@'+name+'@@',t)
for name in ['fields.json','vendor/hide.png','vendor/olb3-relief.png']:
 data=(research/name).read_bytes()
 lab=one(lab,'@@'+name+'@@',data.decode().strip() if name.endswith('.json') else b64encode(data).decode())
# Same source in both main threads and in workerSource. Ground contact remains client-owned.
solvers=''.join(read(k+'.js') for k in ('separation','recovery','first-hit'))
core=one(read('physics.js'),'  root.BallPhysics.workerSource=',"""  const P=root.BallPhysics;
"""+read('decay.js')+"""
  P.flightStep=spinStep;
  root.BallPhysics.workerSource=""")
core=solvers+core+"""if(typeof document!=='undefined'){
 BallPhysics.workerSource=document.currentScript.textContent.split('/* Experimental seam-response model v4.')[0]+BallPhysics.workerSource;
}
"""
for n in ['separation','first-hit','recovery']:lab=one(lab,'<script>@@'+n+'@@</script>','')
lab=one(lab,'@@physics@@',core)
assert '@@' not in lab
game=one(game,game.split('<script id="physics">')[1].split('</script>')[0],core)
game=game.replace('0.8.1 · 검수 스냅샷','0.8.2 · 공력 비교').replace('0.8.1 CONTACT LAB','0.8.2 AERO')
game=one(game,'실밥 공력은 양쪽 항상 적용.','양쪽에 같은 실밥 모델을 적용하며 B는 실밥력을 끕니다.')
panel=read('panel.html').strip()
game=one(game,next(x for x in game.splitlines() if x.startswith('aeroPanel.innerHTML=')),'aeroPanel.innerHTML=`'+panel+'`;')
game=one(game,'if(aeroControl)aeroControl.disabled=running;',"""if(aeroControl){aeroControl.disabled=running;document.getElementById('aero-decay').disabled=running}""")
game=one(game,'p.aeroModel=aeroModelSelect.value;',"""p.aeroModel=aeroModelSelect.value;
 p.sswMode=['A','B'].includes(p.aeroModel)?'legacy':p.aeroModel;
 p.spinDecay=document.getElementById('aero-decay').checked;
 """)
assert game.count('BallPhysics.step(')==3
game=game.replace('BallPhysics.step(','BallPhysics.flightStep(')
game=one(game,'ball.q=state.q;','ball.q=state.q;if(state.w)ball.w=state.w;')
# Discard the pre-impact state.w in predictors so a rebound starts with the contact solver's omega.
assert game.count('angularVelocity:spin});')==2
game=game.replace('angularVelocity:spin});','angularVelocity:spin});if(state.w){spin=state.w;delete state.w}')
save(D/'catchball-0.8.2.html',game)
save(root/'lab/Baseball-Aero-Lab-2.2.html',lab)
