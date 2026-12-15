import sys
from pathlib import Path
src,out=map(Path,sys.argv[1:]);s=src.read_text()
def change(old,new):
 global s
 assert s.count(old)==1,old
 s=s.replace(old,new)
change("let audio=null, outputBus=null;","""let audio=null, outputBus=null, foleyWake=null;
function wakeFoley(){
 if(!audio)return;
 const request=audio.resume();
 foleyWake=request;
 request.catch(()=>{}).finally(()=>{if(foleyWake===request)foleyWake=null});
}
function pauseFoley(){
 if(!audio)return;
 foleyWake=null;
 audio.suspend().catch(()=>{});
}""")
change('syncVolume();audio.resume().catch(()=>{});','syncVolume();wakeFoley();')
change("if(!audio||audio.state!=='running'||outputBus.gain.value===0", "if(!audio||(audio.state!=='running'&&!(audio.state==='suspended'&&foleyWake&&menuState==='play'))||outputBus.gain.value===0")
change("pick=null;originalPause();if(document.pointerLockElement)", "pick=null;originalPause();if(menuState==='pause')pauseFoley();if(document.pointerLockElement)")
change("resumeGame=()=>{originalResume();inspect=false;requestLock();log('resume')}","resumeGame=()=>{wakeFoley();originalResume();inspect=false;requestLock();log('resume')}")
with out.open('x') as f:f.write(s)
