from pathlib import Path
import base64,re,json
p=Path(__file__).resolve().parent;game=p.parent;shared=game/'v072'
h=(game/'캐치볼-0.4.1.html').read_text(encoding='utf-8');s=(game/'v041/game.js').read_text(encoding='utf-8');assert h.count(s)==1
# Keep the actual original controller and all its symbols. Patches are integration points, not a reimplementation.
s=s.replace("if(stage!=='receive')return;", "if(stage!=='receive'||window.Unified?.loose)return;")
s=s.replace("}else{stage='miss';nextAt=Infinity;", "}else{stage='miss';nextAt=Infinity;window.Unified?.handoff(active,event.arrival,false);")
s=s.replace("if(running&&stage==='finish'&&now>=nextAt)next(now);", "if(running&&stage==='finish'&&now>=nextAt&&!window.Unified?.loose)next(now);")
s=s.replace('randomizeGameRpms();startPending=true;', 'startPending=true;')
s=s.replace("returnResolved=true;stage='finish';nextAt=partnerCaught?", "if(!partnerCaught)window.Unified?.handoff(outgoing,t,true);returnResolved=true;stage='finish';nextAt=partnerCaught?")
s=s.replace("if(menuState!=='play'||!active||!['transfer','held','miss'].includes(stage)","if(window.Unified?.loose)return;\n if(menuState!=='play'||!active||!['transfer','held','miss'].includes(stage)")
s=s.replace("x:Math.max(-1.2,Math.min(1.2,m.x+m.vx*dt)),z:Math.max(minZ,Math.min(maxZ,m.z+m.vz*dt))", "x:Math.max(-11,Math.min(11,m.x+m.vx*dt)),z:Math.max(-15,Math.min(30,m.z+m.vz*dt))")
s=s.replace("if(e.code==='ShiftLeft'||e.code==='ShiftRight'){", "if(e.code==='KeyE'&&down&&!e.repeat){window.Unified?.pickup(clock());return}\n if(e.code==='Space'&&down&&!e.repeat){e.preventDefault();window.Unified?.jump(clock());return}\n if(e.code==='ShiftLeft'||e.code==='ShiftRight'){")
s=s.replace("beginAssist(clock(e.timeStamp));return", "{if(window.Unified?.shouldScoop(clock()))scoops.push(clock());else beginAssist(clock(e.timeStamp))}return")
s=s.replace(' resolveContact(now);',' window.Unified?.preContact(now);\n resolveContact(now);')
s=s.replace('if(!returnResolved&&(', 'if(!returnResolved&&!window.Unified?.loose&&(')
s=s.replace('released=true;releaseAt=now;lastAiRelease=now','released=true;releaseAt=now;lastAiRelease=now;window.Unified?.noteRelease(\'partner\',active,now)')
s=s.replace("stage='throw';showPitchStats","stage='throw';releaseAt=now;window.Unified?.noteRelease('player',outgoing,now);showPitchStats")
s=s.replace('exitBtn.onclick=()=>{','exitBtn.onclick=()=>{window.Unified?.clearSession();')
s=s.replace("if(stage==='windup'&&now>=releaseAt)","if(stage==='windup'&&outgoing&&now>=releaseAt)")
s=s.replace("if(e.data.returning){if(e.data.throwId===activeThrowId)outgoing=e.data;return}","if(e.data.returning){if(e.data.throwId===activeThrowId){outgoing=e.data;releaseAt=Math.max(releaseAt,clock()+300);stage='windup';}return}")
# Original config fields and input logic stay; remove only prohibited experimental seam controls from view.
s=s.replace("const seamOptions=()=>seamExperimentToggle.checked?{seamExperiment:true,seamHeightMm:Number(seamHeightInput.value)}:{seamExperiment:false};", "seamPanel.hidden=true;const seamOptions=()=>({seamExperiment:false});")
s=s.replace("min=\"12\"", "min=\"8\"").replace('value<12','value<8').replace('12~30','8~30')
s=s.replace('const eyeDepth=.78;','const eyeDepth=.44;')
s=s.replace('cameraYaw=Math.max(-1.35,Math.min(1.35,cameraYaw+(e.movementX||0)*.003));','cameraYaw+=(e.movementX||0)*.003;if(keys.size)recordMotion(clock(e.timeStamp));')
s=s.replace('vx:dx*scale,vz:dz*scale','vx:(dx*Math.cos(cameraYaw)+dz*Math.sin(cameraYaw))*scale,vz:(dz*Math.cos(cameraYaw)-dx*Math.sin(cameraYaw))*scale')
s=s.replace('button.onclick=()=>{','button.onclick=()=>{window.Unified?.forceFirstPerson();window.Unified?.requestLock();')
s=s.replace('function resumeGame(){','function resumeGame(){window.Unified?.forceFirstPerson();window.Unified?.requestLock();')
s=s.replace('for(let i=0;i<3;i++)schedule();','')
# All movement samples use the simulation clock once the coordinator loads.
s=s.replace("function recordMotion(t){", "function recordMotion(t){t=window.V06?.motionTime()??t;")
# 0.7.2 analytic acceleration over each input segment; same world bounds.
s=s.replace("const m=motion[i],dt=Math.max(0,(t-m.t)/1000);", "const m=motion[i],dt=Math.max(0,(t-m.t)/1000),tau=.16,decay=Math.exp(-dt/tau),vx0=m.vx0??m.vx,vz0=m.vz0??m.vz;const px=m.x+m.vx*dt+(vx0-m.vx)*tau*(1-decay),pz=m.z+m.vz*dt+(vz0-m.vz)*tau*(1-decay);")
s=s.replace("x:Math.max(-11,Math.min(11,m.x+m.vx*dt)),z:Math.max(-15,Math.min(30,m.z+m.vz*dt))", "x:Math.max(-11,Math.min(11,px)),z:Math.max(-15,Math.min(30,pz)),vx:m.vx+(vx0-m.vx)*decay,vz:m.vz+(vz0-m.vz)*decay")
s=s.replace("const scale=2.4/(Math.hypot(dx,dz)||1);", "const scale=(window.V072Run&&keys.has('KeyW')?4.6:2.4)/(Math.hypot(dx,dz)||1);")
s=s.replace("motion.push({...f,t,vx:", "motion.push({...f,t,vx0:f.vx||0,vz0:f.vz||0,vx:")
# 0.6 keeps original menu/settings/clock/input/charge, replaces the frame coordinator.
s=s[:s.index('function frame(real){')]+"function frame(real){window.V06?.tick(real);requestAnimationFrame(frame)}\nrequestAnimationFrame(frame);"
s=s.replace("if(menuState!=='play'||!active||!['transfer','held','miss'].includes(stage)","if(menuState!=='play'||!active||stage!=='held'")
s=s.replace("releasePointerLock();", "if(menuState!=='play')releasePointerLock();")
s=s.replace('Math.max(-.6,Math.min(1.1,cameraLookTarget+', 'Math.max(-1.65,Math.min(1.65,cameraLookTarget+')
# Shift remains one physical press; a held second Shift cannot retrigger it.
s=s.replace("if(down&&!e.repeat)beginAssist(clock(e.timeStamp));return}", "window.V06?.shiftKey(e,down);return}")
s=s.replace("if(down&&!e.repeat){if(window.Unified?.shouldScoop(clock()))scoops.push(clock());else beginAssist(clock(e.timeStamp))}return}","window.V06?.shiftKey(e,down);return}")
assert 'window.V06?.shiftKey(e,down);return}' in s
# Pause deliberately releases after its explicit menu transition in the module wrapper.
h=h.replace((game/'v041/game.js').read_text(encoding='utf-8'),s)
h=h.replace('p.ground=true;',"if(settings?.preset)p.preset=settings.preset;p.seamOn=true;p.seam=Math.max(.001,p.seam);p.ground=true;")
# Original generated physics, including wind and ground adapters, remains the baseline.
h=h.replace('speed:[38,189]','speed:[1,189]').replace('Math.abs(a)>1.3','Math.abs(a)>Math.PI')
# Game-world planes may span the whole practice area; lab source is not edited.
h=h.replace('endZ>0||endZ< -12','endZ>32||endZ< -40').replace('homeZ< -4||homeZ>4','homeZ< -40||homeZ>32')
h=h.replace("throw Error('4초 이내 목표면에 도달하지 못했습니다.');", "return {samples,p:{...p},angles:[...angles],dt,end:samples[samples.length-1],home:home||samples[samples.length-1],freeFlight:true};")
h=h.replace('if(p.aimTarget){','if(p.aimTarget&&initialState.position[2]>p.aimTarget[2]){')
h=h.replace('[yaw,pitch]=BallPhysics.solveAim(p,{...initialState,q:BallPhysics.initial(p)},p.aimTarget,[yaw,pitch],p.aimOffset||[0,0]);','try{[yaw,pitch]=BallPhysics.solveAim(p,{...initialState,q:BallPhysics.initial(p)},p.aimTarget,[yaw,pitch],p.aimOffset||[0,0]);}catch(error){p={...p,aimFallback:String(error.message)};}')
h=h.replace('true,targetZ-8,initialState,targetZ);','true,targetZ>=initialState.position[2]?-32:targetZ-8,initialState,targetZ>=initialState.position[2]?-32:targetZ);')
h=h.replace('arrival:flight.home.t,contact:flight.home.p','arrival:targetZ>=initialState.position[2]?Infinity:flight.home.t,contact:flight.home.p')
h=h.replace('if(!Number.isFinite(speed)||speed<=0||range<=.01)', 'if(!Number.isFinite(speed)||speed<=0||range<=.01||dz<=.01)')
h=h.replace('return BallPhysics.solveAim(params,start,target,[yaw+offset[0],pitch+offset[1]],offset)', 'try{return BallPhysics.solveAim(params,start,target,[yaw+offset[0],pitch+offset[1]],offset)}catch(error){return [fallback.yaw+offset[0],fallback.pitch+offset[1]]}')
h=h.replace('function spin(p){','function spin(p){if(p.angularVelocity)return [...p.angularVelocity];')
h=h.replace('const samples=experiment?olb3Samples:seamSamples;', 'const measured=experiment||p.useOLB3!==false;const samples=measured?olb3Samples:seamSamples;').replace('const n=experiment?sample:sample.n','const n=measured?sample:sample.n').replace('const weight=experiment?','const weight=measured?')
h=h.replace('<title>캐치볼 · 오후 훈련장 0.4.1</title>','<title>캐치볼 0.7.2.1 · 개발 중</title>').replace('<h1>오후 훈련장</h1>','<h1>캐치볼 0.7.2.1 · 개발 중</h1>').replace('value="42"','value="55"')
h+='<style>canvas:not(#legacy3d){opacity:0} #menu{z-index:30}</style><script>'+ (shared/'seams.js').read_text(encoding='utf-8')+'</script><script>'+(shared/'contact.js').read_text(encoding='utf-8')+'</script><script>'+(shared/'readiness.js').read_text(encoding='utf-8')+'</script><script>'+(shared/'reflex.js').read_text(encoding='utf-8')+'</script>'
def uri(t):return 'data:text/javascript;base64,'+base64.b64encode(t.encode()).decode()
character=p/'assets/candidate-character.glb'
if not character.is_file():
    character=game/'v071/assets/candidate-character.glb'
t=uri((game/'v05-release/vendor/three.module.js').read_text(encoding='utf-8'));r=uri((p/'rig.js').read_text(encoding='utf-8').replace('../v05-release/vendor/three.module.js',t));v=(p/'view.js').read_text(encoding='utf-8').replace('../v05-release/vendor/three.module.js',t).replace('./rig.js',r).replace('../v072/skin.js',uri((shared/'skin.js').read_text(encoding='utf-8').replace('../v05-release/vendor/three.module.js',t).replace('__CHARACTER_BASE64__',base64.b64encode(character.read_bytes()).decode()))).replace('../v072/walk.js',uri((shared/'walk.js').read_text(encoding='utf-8')))
v=v.replace('./locomotion0721.js',uri((p/'locomotion0721.js').read_text(encoding='utf-8'))).replace('__ARM_SWING_0721__',(p/'assets/arm-swing0721.json').read_text(encoding='utf-8').strip())
h+='<script type="module">'+v+'</script>'
(game/'캐치볼-0.7.2.1.html').write_text(h,encoding='utf-8');print(len(h.encode()))
