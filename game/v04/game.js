const eyeDepth=.78;
const seamPanel=document.createElement('section');
seamPanel.style.cssText='margin-top:18px;padding-top:12px;border-top:1px solid #6b8375;font-size:13px';
seamPanel.innerHTML='<label style="display:block"><input id="seamExperimentToggle" type="checkbox" style="width:auto"> 돌출 공력 실험 사용</label><label style="display:block;margin-top:8px">가설 높이 <output id="seamHeightOutput">0.7874 mm</output><input id="seamHeightInput" type="range" min="0" max="2" step="0.0001" value="0.7874"></label><p style="font-size:12px;line-height:1.5">기본은 기존 공력 모델입니다. OLB3(YCB 055) 자료는 보이는 실밥 배치만 제공하며 실밥 높이를 측정하지 않았습니다. 0.7874 mm는 별도 NASA MLB 참조 프로파일이고, 높이별 힘 배율은 미보정 가설입니다. 실험 결과를 실측 검증으로 해석하지 마세요. 데이터: YCB OLB3, CC BY 4.0.</p>';
document.getElementById('cfg').append(seamPanel);
const seamExperimentToggle=seamPanel.querySelector('#seamExperimentToggle');
const seamHeightInput=seamPanel.querySelector('#seamHeightInput');
const seamHeightOutput=seamPanel.querySelector('#seamHeightOutput');
const seamOptions=()=>seamExperimentToggle.checked?{seamExperiment:true,seamHeightMm:Number(seamHeightInput.value)}:{seamExperiment:false};
const distancePanel=document.createElement('section');
distancePanel.style.cssText='margin-top:14px;padding-top:12px;border-top:1px solid #6b8375;font-size:13px';
distancePanel.innerHTML='<label>상대와 거리 <output id="distanceOutput">17.2 m</output><input id="distanceRange" type="range" min="12" max="30" step="0.1" value="17.2" aria-label="상대와 거리"></label><label style="display:block;margin-top:8px">거리 직접 입력 (m)<input id="distanceNumber" type="number" min="12" max="30" step="0.1" value="17.2" aria-label="상대와 거리 직접 입력"></label><small>선수 사이 거리는 12~30m입니다. 이동 중에는 현재 거리가 화면에 표시됩니다.</small><label style="display:block;margin-top:10px">상대 포구 반응시간 <output id="reactionOutput">320 ms</output><input id="reactionInput" type="range" min="100" max="800" step="20" value="320" aria-label="상대 포구 반응시간"></label><small>짧을수록 빠르게 반응합니다. 반응 후의 이동 범위에 따라 포구 여부가 달라집니다.</small>';
document.getElementById('cfg').prepend(distancePanel);
const distanceRange=distancePanel.querySelector('#distanceRange');
const distanceNumber=distancePanel.querySelector('#distanceNumber');
const distanceOutput=distancePanel.querySelector('#distanceOutput');
const reactionInput=distancePanel.querySelector('#reactionInput');
const reactionOutput=distancePanel.querySelector('#reactionOutput');
const distanceDisplay=document.createElement('span');
distanceDisplay.style.cssText='display:block;font-size:11px;font-weight:normal;line-height:1.4';
let targetDistance=17.2,partnerReactionMs=320;
document.getElementById('score').prepend(distanceDisplay);
const pitchFields=[
 ['speed','구속','km/h',40,180,1],
 ['rpm','회전수','RPM',0,5500,100],
 ['axis','회전축','°',-180,180,1],
 ['gyro','자이로 기울기','°',-90,90,1],
 ['phase','초기 위상','°',0,360,5],
 ['rx','릴리스 좌우','m',-2,2,.05],
 ['ry','릴리스 높이','m',.5,3,.05],
 ['extension','투구판 앞 릴리스','m',0,3,.05],
 ['drag','항력 계수 · 가설','',0,.7,.01],
 ['seam','실밥 계수 · 가설','',0,.2,.01]
];
const pitchDefaults={
 player:{speed:120,rpm:1080,axis:7,gyro:10,phase:180,rx:-.28,ry:1.72,extension:1.25,drag:.34,seam:.07},
 partner:{speed:77,rpm:1080,axis:7,gyro:10,phase:180,rx:-.28,ry:1.72,extension:1.25,drag:.34,seam:.07}
};
const pitchSettingsPanel=document.createElement('details');
pitchSettingsPanel.style.cssText='margin-top:14px;font-size:13px';
pitchSettingsPanel.innerHTML='<summary>나와 파트너의 투구 변수</summary><p style="font-size:12px;line-height:1.5">실험실의 릴리스·회전·공력 입력값을 적용합니다. 내 구속은 최대값이며 마우스를 누르는 시간에 따라 40~100%로 적용됩니다. 조준 방향은 마우스로 정합니다.</p>';
const pitchSettingControls=[];
for(const side of ['player','partner']){
 const group=document.createElement('details');
 group.style.cssText='margin-top:8px';
 group.innerHTML=`<summary>${side==='player'?'나의 송구':'파트너의 투구'}</summary><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px"></div>`;
 const grid=group.querySelector('div');
 for(const [key,label,unit,min,max,step] of pitchFields){
  const field=document.createElement('input');
  field.type='number';field.id=`pitch-${side}-${key}`;field.min=String(min);field.max=String(max);field.step=String(step);field.value=String(pitchDefaults[side][key]);
  field.setAttribute('aria-label',`${side==='player'?'나':'파트너'} ${label}`);
  const wrapper=document.createElement('label');
  wrapper.style.cssText='display:block;min-width:0';
  wrapper.append(`${label}${unit?' ('+unit+')':''}`,field);
  grid.append(wrapper);pitchSettingControls.push(field);
 }
 pitchSettingsPanel.append(group)
}
const pitchSettingsStatus=document.createElement('small');
pitchSettingsStatus.setAttribute('role','status');
pitchSettingsStatus.style.cssText='display:block;margin-top:8px;color:#ffd2a3';
pitchSettingsPanel.append(pitchSettingsStatus);
document.getElementById('cfg').append(pitchSettingsPanel);
function readPitchSettings(side){
 const settings={};
 for(const [key,label,unit,min,max] of pitchFields){
  const field=document.getElementById(`pitch-${side}-${key}`),raw=field.value.trim(),value=Number(raw);
  if(!raw||!Number.isFinite(value)||value<min||value>max)throw Error(`${side==='player'?'나':'파트너'} ${label}은 ${min}~${max}${unit} 범위로 입력하세요.`);
  settings[key]=value
 }
 return settings
}
const flightStats=document.createElement('span');
flightStats.style.cssText='position:fixed;top:88px;right:5%;max-width:90vw;padding:8px 12px;border-radius:20px;background:#18382be8;font-size:12px;font-variant-numeric:tabular-nums;pointer-events:none';
flightStats.hidden=true;document.body.append(flightStats);
const throwPowerPanel=document.createElement('section');
throwPowerPanel.id='throwPowerPanel';
throwPowerPanel.style.cssText='position:fixed;left:5%;bottom:14%;width:min(230px,88vw);padding:10px 14px;border-radius:6px;background:#122d28eb;color:#fff6df;z-index:5;font-size:13px;pointer-events:none';
throwPowerPanel.innerHTML='<label>송구 세기 <output id="throwPowerOutput">40%</output><progress id="throwChargeMeter" max="100" value="0" aria-label="송구 세기 충전"></progress></label><small>마우스를 누르고 유지한 뒤 놓으세요 · 최대 1초</small>';
throwPowerPanel.hidden=true;document.body.append(throwPowerPanel);
const throwPowerOutput=throwPowerPanel.querySelector('#throwPowerOutput');
const throwChargeMeter=throwPowerPanel.querySelector('#throwChargeMeter');
const canvas=document.querySelector('canvas'),scene=canvas.getContext('2d',{alpha:false}),button=document.getElementById('startBtn'),diag=document.querySelector('aside');
function readTargetDistance(){
 const raw=distanceNumber.value.trim(),value=Number(raw);
 if(!raw||!Number.isFinite(value)||value<12||value>30)throw Error('상대 거리는 12~30m 범위로 입력하세요.');
 return value
}
function readPartnerReaction(){
 const value=Number(reactionInput.value);
 if(!Number.isFinite(value)||value<100||value>800)throw Error('상대 반응시간은 100~800ms 범위로 설정하세요.');
 return value
}
let distanceRebuildTimer=0;
function scheduleDistanceRebuild(){
 clearTimeout(distanceRebuildTimer);
 if(!running){button.disabled=true;button.textContent='설정 변경 중…'}
 distanceRebuildTimer=setTimeout(()=>{distanceRebuildTimer=0;rebuildQueue()},180)
}
function syncDistance(source){
 const value=Number(source.value);
 if(!Number.isFinite(value)||value<12||value>30){scheduleDistanceRebuild();return}
 targetDistance=value;if(source!==distanceRange)distanceRange.value=String(value);if(source!==distanceNumber)distanceNumber.value=String(value);
 distanceOutput.value=value.toFixed(1)+' m';updateDistanceDisplay();scheduleDistanceRebuild()
}
distanceRange.oninput=()=>syncDistance(distanceRange);
distanceNumber.oninput=()=>syncDistance(distanceNumber);
reactionInput.oninput=()=>{reactionOutput.value=Number(reactionInput.value)+' ms';partnerReactionMs=readPartnerReaction()};
let g=scene;
const gloveLayer=document.getElementById('gloveLayer'),front=gloveLayer.getContext('2d');
const queue=[];
let batch=0;
const worker=new Worker(URL.createObjectURL(new Blob([BallPhysics.workerSource,ThrowPhysics.workerSource,model.textContent,
  'onmessage=e=>{const start=performance.now();try{if(e.data.throwSnapshot){const f=ThrowPhysics.run(e.data.throwSnapshot),xyz=Float64Array.from(f.samples.flatMap(s=>s.p));postMessage({session:e.data.session,batch:e.data.batch,returning:true,throwId:e.data.throwId,p:f.p,xyz,dt:f.dt,end:f.end.t,arrival:f.end.t,contact:f.end.p,reason:f.reason,ms:performance.now()-start},[xyz.buffer]);return}const p=e.data.params||pitchConditions(e.data.session,e.data.index);if(!e.data.params)Object.assign(p,e.data.pitchOptions||{},e.data.seamOptions||{});const f=prepare(p);postMessage({...f,session:e.data.session,index:e.data.index,batch:e.data.batch,returning:!!e.data.params,throwId:e.data.throwId,ms:performance.now()-start},[f.xyz.buffer])}catch(error){postMessage({session:e.data.session,batch:e.data.batch,returning:!!e.data.throwSnapshot||!!e.data.params,throwId:e.data.throwId,error:error.message||String(error)})}}'],{type:'text/javascript'})));
let sessionSeed=crypto.getRandomValues(new Uint32Array(1))[0];
let pitchIndex=0,running=false,active=null,releaseAt=0,nextAt=0,hits=0,total=0;
let hand={x:-.10,y:1.32},w,h,focal,lastCost=0;
function resize(){w=innerWidth;h=innerHeight;focal=h/(2*Math.tan(Number(fov.value)*Math.PI/360));if(w<=600){throwPowerPanel.style.top='17%';throwPowerPanel.style.bottom='auto';throwPowerPanel.style.left='4%'}else{throwPowerPanel.style.top='';throwPowerPanel.style.bottom='14%';throwPowerPanel.style.left='5%'}const d=Math.min(devicePixelRatio,1.5);canvas.width=w*d;canvas.height=h*d;scene.setTransform(d,0,0,d,0,0);gloveLayer.width=canvas.width;gloveLayer.height=canvas.height;front.setTransform(d,0,0,d,0,0)}
onresize=resize;resize();fov.oninput=()=>{fov.closest('label').querySelector('output').value=fov.value+"°";if(menuState==='play')resize()};
let menuState='home',pausedAt=0,pauseTotal=0,settingsParent='home';
function clock(real=performance.now()){return (menuState==='play'?real:pausedAt)-pauseTotal}
worker.onmessage=e=>{
 if(e.data.session!==sessionSeed||e.data.batch!==batch)return;
 if(e.data.error){
   if(e.data.returning&&e.data.throwId===activeThrowId){stage='error';running=false}
   msg.textContent='물리 계산 실패 · '+e.data.error;return
 }
 if(e.data.returning){if(e.data.throwId===activeThrowId)outgoing=e.data;return}
 queue.push(e.data);if(!running&&queue.length===3){button.disabled=false;button.textContent='새 캐치볼 시작'}
};
worker.onerror=()=>{stage='error';running=false;msg.textContent='물리 계산 실패 · 브라우저를 새로고침하세요'};
function schedule(){const pitchOptions=readPitchSettings('partner');pitchOptions.distance=readTargetDistance();worker.postMessage({session:sessionSeed,index:pitchIndex++,batch,seamOptions:seamOptions(),pitchOptions})}
function rebuildQueue(){
 if(running)return;
 try{readPitchSettings('player');readPitchSettings('partner');targetDistance=readTargetDistance();partnerReactionMs=readPartnerReaction();pitchSettingsStatus.textContent=''}
 catch(error){batch++;pitchIndex=0;queue.length=0;button.disabled=true;button.textContent='설정값 확인';pitchSettingsStatus.textContent=error.message;msg.textContent='설정 오류 · '+error.message;return}
 batch++;pitchIndex=0;queue.length=0;button.disabled=true;button.textContent='공 준비 중…';
 for(let i=0;i<3;i++)schedule()
}
seamExperimentToggle.onchange=()=>{seamHeightInput.disabled=!seamExperimentToggle.checked;rebuildQueue()};
seamHeightInput.oninput=()=>{seamHeightOutput.value=Number(seamHeightInput.value).toFixed(4)+' mm'};
seamHeightInput.onchange=rebuildQueue;
pitchSettingControls.forEach(field=>field.onchange=rebuildQueue);
for(let i=0;i<3;i++)schedule();
function showPitchStats(label,p){flightStats.hidden=!p;flightStats.textContent=p?`${label} ${p.speed.toFixed(1)} km/h · ${p.rpm.toFixed(0)} RPM · 축 ${p.axis.toFixed(1)}° / 자이로 ${p.gyro.toFixed(1)}°`:''}
function next(now){if(!queue.length){msg.textContent='다음 공 계산 중';return}stage='receive';inputs.splice(0,inputs.length-1);scoops=scoops.filter(t=>t>now-420);released=false;contactEvent=null;motion.splice(0,motion.length-1);caught=null;rushed=false;outgoing=null;throwPlan=null;activeThrowId=++nextThrowId;active=queue.shift();schedule();releaseAt=Math.max(now+1150,lastAiRelease+5000);showPitchStats('상대 투구',active.p);msg.textContent='WASD 이동 · 마우스 글러브 · 포켓 자동 포구 · 스페이스 스쿱'}

let stage='idle',body=0,bodyZ=0,lastAiRelease=-Infinity,released=false,contactEvent=null,caught=null,rushed=false,outgoing=null,handReady=0;
let throwPlan=null,charge=null,activeThrowId=0,nextThrowId=0,tries=0,returns=0;
const keys=new Set(),motion=[{t:0,x:0,z:0,vx:0,vz:0}];
function feet(t){
 let i=motion.length-1;while(i>0&&motion[i].t>t)i--;
 const m=motion[i],dt=Math.max(0,(t-m.t)/1000);
 const minZ=Math.max(-4,targetDistance-30),maxZ=Math.min(4,targetDistance-12);
 return {x:Math.max(-1.2,Math.min(1.2,m.x+m.vx*dt)),z:Math.max(minZ,Math.min(maxZ,m.z+m.vz*dt))};
}
function updateDistanceDisplay(now=clock()){distanceDisplay.textContent='상대 거리 '+(targetDistance-feet(now).z).toFixed(1)+' m'}
function recordMotion(t){
 const f=feet(t),dx=Number(keys.has('KeyD'))-Number(keys.has('KeyA')),dz=Number(keys.has('KeyW'))-Number(keys.has('KeyS'));
 const scale=2.4/(Math.hypot(dx,dz)||1);
 motion.push({...f,t,vx:dx*scale,vz:dz*scale})
}
function crossing(now){
 if(!released||now<releaseAt)return null;
 const end=Math.min((now-releaseAt)/1000,active.end);
 const gap=t=>position(active,t)[2]-poseAt(releaseAt+1000*t).z;
 if(gap(end)>0)return null;
 let lo=0,hi=end;for(let i=0;i<32;i++){const mid=(lo+hi)/2;if(gap(mid)>0)lo=mid;else hi=mid}
 const contact=position(active,hi),prior=position(active,Math.max(0,hi-.001));
 return {arrival:hi,contact,incoming:BallPhysics.unit(contact.map((n,i)=>prior[i]-n)),p:active.p}
}
const rest={x:-.10,y:1.32,look:0};
let inputs=[{t:0,from:rest,to:rest}],scoops=[];
function aimAt(t){
 let i=inputs.length-1;while(i>0&&inputs[i].t>t)i--;
 const e=inputs[i],k=1-Math.exp(-Math.max(0,t-e.t)/100);
 return {x:e.from.x+(e.to.x-e.from.x)*k,y:e.from.y+(e.to.y-e.from.y)*k,look:e.from.look+(e.to.look-e.from.look)*k}
}
function poseAt(t){
 const a=aimAt(t),foot=feet(t);
 const start=scoops.findLast(stamp=>stamp<=t)??-Infinity;
 const phase=(t-start)/420;
 const sweep=phase>=0&&phase<=1?Math.sin(Math.PI*phase)**2:0;
 const low=Math.max(0,Math.min(1,(1.26-a.y)/.85));
 const high=Math.max(0,Math.min(1,(a.y-1.48)/.62));
 const roll=.64*Math.tanh(a.x*2.1)+2.48*low-.16*high;
 return {x:foot.x+a.x,y:Math.max(.04,a.y-.46*a.look-.25*sweep),z:foot.z+.105*sweep,
 body:foot.x,roll,normal:BallPhysics.unit([-.36*a.x,.14+.65*low-.22*high,.98]),open:.96-.23*low,scooping:sweep>.035,look:a.look}
}
function move(e){
 if(menuState!=='play')return;
 const t=clock(e.timeStamp),x=e.clientX/w-.5,y=e.clientY/h-.5;
 const to={x:Math.max(-.88,Math.min(.88,x*1.45)),y:1.40-y*1.62,look:Math.max(0,Math.min(1,(y-.08)*2.45))};
 inputs.push({t,from:aimAt(t),to})
}
canvas.onpointermove=move;
function aimAtPartner(x,y,t,origin){
 const foot=feet(t),posture=poseAt(t),look=posture.look;
 const focalNow=h/(2*Math.tan(Number(fov.value)*Math.PI/360));
 const eye=1.65-.46*look,sin=Math.sin(.89*look),cos=Math.cos(.89*look);
 const screenCenter=w/2-(posture.x-foot.x)*focalNow*.12;
 const viewX=(x-screenCenter)/focalNow,viewY=(h*.47-y)/focalNow;
 const direction=[viewX,viewY*cos-sin,viewY*sin+cos];
 const cameraZ=foot.z-eyeDepth,along=(targetDistance-cameraZ)/direction[2];
 if(!Number.isFinite(along)||along<=0)throw Error('상대 방향을 계산할 수 없습니다.');
 const target=[foot.x+direction[0]*along,eye+direction[1]*along,targetDistance];
 const release=origin||[foot.x+.18,1.46,foot.z+.18];
 const dx=target[0]-release[0],dy=target[1]-release[1],dz=target[2]-release[2];
 return {yaw:Math.max(-.75,Math.min(.75,Math.atan2(-dx,dz))),pitch:Math.max(-.65,Math.min(.65,Math.atan2(dy,Math.hypot(dx,dz))))}
}
function beginReturn(chargeInfo,eventTime,power){
 if(throwPlan)return;
 try{
   const base=pitchConditions(sessionSeed^0x6273,tries+1,true,false),seam=active.p;
   const player=readPitchSettings('player');
   Object.assign(base,player);
   base.wind=[-base.wind[0],base.wind[1],-base.wind[2]];
   if(seam.seamExperiment){base.seamExperiment=true;base.seamHeightMm=seam.seamHeightMm}
   else base.seamExperiment=false;
   const quick=chargeInfo.quick;
   const foot=feet(eventTime),firstAim=aimAtPartner(chargeInfo.x,chargeInfo.y,eventTime);
   const hand=ThrowPhysics.pose(.5,firstAim).hand;
   const release=[foot.x+hand[0]-.18-player.rx,1.46+(hand[1]-1.45)+(player.ry-1.72),foot.z+.18-(hand[2]-18.6)-(player.extension-1.25)];
   const aim=aimAtPartner(chargeInfo.x,chargeInfo.y,eventTime,release);
   const skill=Math.max(0,Math.round(70-caught.grip*30-(quick?20:0))),sequence=tries+1;
   const candidate=ThrowAuto.plan(base,aim,power,skill,String(sessionSeed),sequence,eventTime-(quick?120:0));
   const generatedSpeed=BallPhysics.length(candidate.initial.v)*3.6;
   const actualSpeed=Math.min(player.speed,player.speed*power*(1+candidate.error.speedPercent/100));
   candidate.initial.v=BallPhysics.scale(candidate.initial.v,actualSpeed/generatedSpeed);
   candidate.params.speed=actualSpeed;
   candidate.nominalSpeedKmh=player.speed*power;
   const position=candidate.initial.p;
   candidate.initial.p=[
     -(foot.x+.28)-(position[0]-.18)+(player.rx+.28),
     1.46+(position[1]-1.45)+(player.ry-1.72),
     targetDistance-foot.z-.18+(position[2]-18.6)+(player.extension-1.25)
   ];
   candidate.rushed=quick;candidate.skill=skill;candidate.power=power;candidate.grip=caught.grip;
   keys.clear();recordMotion(eventTime);
   tries=sequence;throwPlan=candidate;outgoing=null;rushed=quick;
   activeThrowId=++nextThrowId;releaseAt=candidate.releaseMs;stage='windup';
   worker.postMessage({session:sessionSeed,batch,throwId:activeThrowId,throwSnapshot:candidate});
   updateScore();msg.textContent=quick?'빠른 송구 시도 · 자동 스텝 후 릴리스':'정돈한 송구 · 자동 스텝 후 릴리스';
 }catch(error){msg.textContent='송구 준비 실패 · '+error.message}
}
function throwStrength(heldMs){return .4+.6*Math.min(1,Math.max(0,heldMs)/1000)}
function updateThrowCharge(now){
 const fraction=charge?Math.min(1,Math.max(0,now-charge.startedAt)/1000):0;
 throwChargeMeter.value=fraction*100;
 throwPowerOutput.value=Math.round(throwStrength(fraction*1000)*100)+'%'
}
function finishReturnCharge(e){
 if(!charge||charge.pointerId!==e.pointerId)return;
 const info=charge;charge=null;
 if(menuState!=='play')return;
 const eventTime=clock(e.timeStamp);
 beginReturn(info,eventTime,throwStrength(eventTime-info.startedAt))
}
canvas.onpointerdown=e=>{
 if(menuState!=='play'||!active||e.button!==0)return;
 const eventTime=clock(e.timeStamp);
 resolveContact(eventTime);
 if((stage==='transfer'||stage==='held')&&!charge&&!throwPlan){
   charge={startedAt:eventTime,quick:stage==='transfer'&&eventTime<handReady,x:e.clientX,y:e.clientY,pointerId:e.pointerId};
   updateThrowCharge(eventTime);e.preventDefault()
 }
};
window.addEventListener('pointerup',finishReturnCharge);
window.addEventListener('pointercancel',e=>{if(charge?.pointerId===e.pointerId){charge=null;updateThrowCharge(clock())}});
function key(e,down){
 if(e.code==='Escape'&&down&&!e.repeat){e.preventDefault();if(menuState==='play')pauseGame();else if(menuState==='pause')resumeGame();else if(menuState==='settings')showMenu(settingsParent);else if(menuState==='guide')showMenu('home');return}
 if(menuState!=='play')return;
 if(e.code==='Space'){e.preventDefault();if(down&&!e.repeat&&stage==='receive'&&clock()- (scoops.at(-1)??-Infinity)>420)scoops.push(clock());return}
 if(e.code==='Backquote'&&down){diag.hidden=!diag.hidden;return}
 if((down&&e.repeat)||!running||!['KeyW','KeyA','KeyS','KeyD'].includes(e.code))return;
 e.preventDefault();if(keys.has(e.code)===down)return;
 if(down)keys.add(e.code);else keys.delete(e.code);
 recordMotion(clock(e.timeStamp))
}
onkeydown=e=>key(e,true);onkeyup=e=>key(e,false);
function showMenu(which){
 menuState=which;menu.hidden=which==='play';
 for(const [id,name] of [['home','home'],['pausePanel','pause'],['cfg','settings'],['guide','guide']])document.getElementById(id).hidden=which!==name;
 seamExperimentToggle.disabled=running;seamHeightInput.disabled=running||!seamExperimentToggle.checked;
 pitchSettingControls.forEach(field=>field.disabled=running);distanceRange.disabled=distanceNumber.disabled=reactionInput.disabled=running;
 menuTitle.textContent=({home:'오후 훈련장',pause:'잠시 멈춤',settings:'환경설정',guide:'조작 안내'})[which]||'';
 if(which!=='play')menu.querySelector('div:not([hidden]) button:not(:disabled)')?.focus()
}
function pauseGame(){
 if(menuState!=='play')return;
 pausedAt=performance.now();charge=null;updateThrowCharge(clock(pausedAt));keys.clear();recordMotion(clock(pausedAt));showMenu('pause')
}
function resumeGame(){pauseTotal+=performance.now()-pausedAt;showMenu('play');resize();canvas.focus()}
button.onclick=()=>{pausedAt=performance.now();pauseTotal=pausedAt;running=true;showMenu('play');resize();next(clock());canvas.focus()};
resumeBtn.onclick=resumeGame;guideBtn.onclick=()=>showMenu('guide');guideBack.onclick=()=>showMenu('home');
cfgBtn.onclick=pauseCfg.onclick=()=>{settingsParent=menuState;showMenu('settings')};cfgBack.onclick=()=>showMenu(settingsParent);
exitBtn.onclick=()=>{
 keys.clear();running=false;stage='idle';active=null;throwPlan=null;charge=null;activeThrowId=++nextThrowId;outgoing=null;lastAiRelease=-Infinity;showPitchStats('',null);
 batch++;hits=total=tries=returns=pitchIndex=0;queue.length=0;inputs=[{t:0,from:rest,to:rest}];scoops=[];motion.splice(0,motion.length,{t:0,x:0,z:0,vx:0,vz:0});
 sessionSeed=(sessionSeed+0x9e3779b9)>>>0;button.disabled=true;button.textContent='공 준비 중…';updateScore();showMenu('home');for(let i=0;i<3;i++)schedule()
};
onblur=pauseGame;document.addEventListener('visibilitychange',()=>{if(document.hidden)pauseGame()});
for(const [event,prop] of [['fullscreenchange','fullscreenElement'],['pointerlockchange','pointerLockElement']])document.addEventListener(event,()=>{if(!document[prop])pauseGame()});
let eyeY=1.65,lookDown=0,viewSin=0,viewCos=1;
function cameraAxes(v){return [v[0],v[1]*viewCos+v[2]*viewSin,-v[1]*viewSin+v[2]*viewCos]}
function project(x,y,z){
 const view=cameraAxes([x-body,y-eyeY,z-bodyZ+eyeDepth]),k=focal/Math.max(.02,view[2]);
 return [w/2-hand.x*focal*.12+view[0]*k,h*.47-view[1]*k,k]
}
function line(a,b,color,size){g.strokeStyle=color;g.lineWidth=size;g.lineCap='round';g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()}
function oval(x,y,rx,ry,color,angle=0){g.fillStyle=color;g.beginPath();g.ellipse(x,y,rx,ry,angle,0,Math.PI*2);g.fill()}
function field(){const horizon=project(0,1.65,30)[1];g.fillStyle='#b8d8d4';g.fillRect(0,0,w,horizon);g.fillStyle='#48765c';g.fillRect(0,horizon,w,h-horizon);
  for(let i=-22;i<=22;i++){const [x,y,k]=project(i*3,2.4,32);oval(x,y,2.3*k,(2+Math.cos(i*13)*.6)*k,'#587c70')}
  const fenceZ=Math.max(27,targetDistance+8),fence=project(0,2.3,fenceZ),base=project(0,0,fenceZ);g.fillStyle='#28574f';g.fillRect(0,fence[1],w,base[1]-fence[1]);
  for(let i=-35;i<=35;i+=3){const x=project(i,0,fenceZ)[0];line([x,fence[1]],[x,base[1]],'#447069',2)}
  for(let z=1;z<fenceZ;z+=4){if(z+2<=bodyZ)continue;const a=project(0,0,Math.max(z,bodyZ)),b=project(0,0,z+2);g.fillStyle='#527d5f';g.fillRect(0,b[1],w,a[1]-b[1])}
  const [x,y,k]=project(0,0,targetDistance);oval(x,y,2.5*k,.24*k,'#b38b66');for(const s of [-1,1])line(project(s*2,0,Math.max(1,bodyZ)).slice(0,2),project(s*2,0,fenceZ-4).slice(0,2),'#c6c6a2',2);
}
function partner(t){const p=active?.p||{rx:-.28,ry:1.72,extension:1.25},z=targetDistance,[x,y,k]=project(0,0,z);
  const pt=(a,b)=>[x+a*k,y-b*k],limb=(a,b,c,s)=>line(pt(...a),pt(...b),c,k*s);
  const lift=Math.max(0,Math.min(1,1+t/.7)),reach=Math.min(1,Math.max(0,1+t/.20)),follow=Math.min(1,Math.max(0,t/.25));
  const palm=[-.22-.28*lift+(.50+p.rx)*reach+.27*follow,1.03+.84*lift+(p.ry-1.87)*reach-.7*follow];
  for(const s of [-1,1]){limb([s*.10,.92],[s*.20,.12],'#e7dfc9',.16);limb([s*.20,.07],[s*.29,.06],'#253f3c',.12)}
  limb([0,.94],[0,1.43],'#d9ae6b',.40);limb([-.14,1.43],[-.42,1.22+.32*lift],'#d6a16f',.12);limb([-.42,1.22+.32*lift],palm,'#d6a16f',.095);
  const target=[.22,1.22];
  if(outgoing&&(stage==='throw'||stage==='finish')){
    const responseTime=Math.max(0,(clock()-releaseAt)/1000-partnerReactionMs/1000);
    const progress=stage==='finish'?1:Math.min(1,responseTime/Math.max(.001,outgoing.arrival-partnerReactionMs/1000));
    const seen=position(outgoing,Math.min(outgoing.arrival,responseTime));
    target[0]+=progress*Math.max(-.84,Math.min(.42,-seen[0]-.22));
    target[1]+=progress*Math.max(-.46,Math.min(.84,seen[1]-1.22));
  }
  limb([.16,1.40],target,'#d6a16f',.12);oval(...pt(...target),k*.13,k*.15,'#714a31');oval(...pt(0,1.69),k*.13,k*.16,'#d5a078');oval(...pt(-.02,1.81),k*.18,k*.075,'#24463f');
  if(t<0)oval(...pt(...palm),k*.037,k*.037,'#fff6dc');
}
let backend='Canvas 2D';
const sprite=document.getElementById('sprite');
const gpu=sprite.getContext('webgl',{alpha:true,antialias:false,powerPreference:'high-performance'});
const seam=Array.from({length:97},(_,i)=>BallPhysics.seamPoint(i*Math.PI/48));
function drawBall(pos,t,p,reverse=false){
 const center=cameraAxes([pos[0]-body,pos[1]-eyeY,pos[2]-bodyZ+eyeDepth]),opt=BallRenderer.optics(center,focal);
 if(!opt)return;
 const [x,y]=project(...pos),q=BallPhysics.orientation(p,t),view=v=>cameraAxes(reverse?[-v[0],v[1],-v[2]]:v);
 const extent=opt.centerDiameter*(opt.distance/center[2])**2;
 const tile=extent>155?320:extent>60?192:80;
 if(sprite.clientWidth!==tile){sprite.style.width=tile+'px';sprite.style.height=tile+'px'}
 const size=tile;
 if(extent>=7&&gpu&&!gpu.isContextLost()&&extent<size*.85&&!p?.seamExperiment){
   const report=BallRenderer.draw(sprite,q,view,{center,focal});
   if(!report.error){backend=report.backend;sprite.style.transform='translate('+(x-size/2)+'px,'+(y-size/2)+'px)';sprite.style.visibility='visible';return}
 }
 backend='Canvas 2D';
 // Perspective silhouette of a sphere is an ellipse away from the optical axis.
 const [cx,cy,z]=center,R=BallPhysics.R,den=z*z-R*R;
 const sx=x+focal*cx*R*R/(z*den),sy=y-focal*cy*R*R/(z*den);
 const b=focal*R/Math.sqrt(den),a=b*Math.sqrt((opt.distance**2-R*R)/den);
 if(sx+a<0||sx-a>w||sy+a<0||sy-a>h)return;
 const light=g.createRadialGradient(sx-b*.28,sy-b*.30,b*.04,sx,sy,a);
 light.addColorStop(0,'#fffef1');light.addColorStop(.7,b<3?'#fffbe6':'#e8e1cf');light.addColorStop(1,'#939789');
 oval(sx,sy,a,b,light,Math.atan2(-cy,cx));
 if(b<2.5)return;
 if(p?.seamExperiment){
   const radius=BallPhysics.R+p.seamHeightMm/1000,pointSize=Math.max(.35,Math.min(1.25,b*.012));
   g.fillStyle='#a45f50';g.beginPath();
   for(const v of OLB3SeamData.points){
     const n=view(BallPhysics.rotate(q,v));
     if(n[0]*cx+n[1]*cy+n[2]*z>=-radius)continue;
     const px=x+focal*((cx+n[0]*radius)/(z+n[2]*radius)-cx/z),py=y-focal*((cy+n[1]*radius)/(z+n[2]*radius)-cy/z);
     g.moveTo(px+pointSize,py);g.arc(px,py,pointSize,0,Math.PI*2)
   }
   g.fill();return
 }
 g.beginPath();let pen=false;
 for(const v of seam){const n=view(BallPhysics.rotate(q,v));
 if(n[0]*cx+n[1]*cy+n[2]*z>=-R){pen=false;continue}
 const px=x+focal*((cx+n[0]*R)/(z+n[2]*R)-cx/z),py=y-focal*((cy+n[1]*R)/(z+n[2]*R)-cy/z);
 g[pen?'lineTo':'moveTo'](px,py);pen=true}
 g.strokeStyle='#a45f50';g.lineWidth=Math.max(.48,b*.045);g.stroke()
}
// The visible part of a sphere nearer than a leather panel is convex.
// Project its tangent contour and its circular intersection with the panel.
function frontCap(pos,plane){
 const c=[pos[0]-body,pos[1]-eyeY,pos[2]-bodyZ+eyeDepth],R=BallPhysics.R;
 const axis=BallPhysics.unit(c),u=BallPhysics.unit(BallPhysics.cross(axis,[0,1,0])),v=BallPhysics.cross(axis,u);
 const d=Math.hypot(...c),inset=-R*R/d,ring=R*Math.sqrt(1-(R/d)**2);
 const dz=plane-pos[2],section=Math.sqrt(Math.max(0,R*R-dz*dz)),points=[];
 function point(dx,dy,dz){points.push(project(pos[0]+dx,pos[1]+dy,pos[2]+dz).slice(0,2))}
 for(let i=0;i<48;i++){const a=i*Math.PI/24,cs=Math.cos(a),sn=Math.sin(a);
   point(section*cs,section*sn,dz);
   const tangent=axis.map((n,j)=>inset*n+ring*(cs*u[j]+sn*v[j]));
   if(tangent[2]<=dz)point(...tangent);
 }
 points.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
 function half(list){const hull=[];for(const p of list){while(hull.length>=2){
 const b=hull[hull.length-1],a=hull[hull.length-2];
 if((b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]))break;hull.pop()}hull.push(p)}hull.pop();return hull}
 return half(points).concat(half(points.reverse()))
}
function recoil(now){if(stage!=='transfer'||!caught||!contactEvent||!['pocket','wrist'].includes(caught.zone))return 0;const u=(now-releaseAt-contactEvent.arrival*1000)/145;return u>0&&u<1?.042*Math.sin(Math.PI*u)*(1-u):0}
function glove(now,pos,right){
 const closed=stage==='transfer';
 const posture=poseAt(now),depth=posture.z-bodyZ-recoil(now);
 // Each panel is projected at its own world depth. Draw it on the near or
 // far side of the ball, splitting the panel mask when the sphere straddles it.
 function panel(depth,hx,hy,paint){
   const z=bodyZ+depth,[x,y,k]=project(hx,hy,z);
   const draw=ctx=>{g=ctx;g.save();g.translate(x,y);
     const c=cameraAxes([hx-body,hy-eyeY,z-bodyZ+eyeDepth]);
     g.transform(1,0,-viewSin*c[0]/c[2],viewCos+viewSin*c[1]/c[2],0,0);
     g.scale(k*.135,k*.135);paint();g.restore()};
   if(!pos||pos[2]+BallPhysics.R<=z){draw(scene);return}
   if(pos[2]-BallPhysics.R>=z){draw(front);return}
   draw(scene);front.save();front.beginPath();front.rect(0,0,w,h);
   const cap=frontCap(pos,z);cap.forEach(([px,py],i)=>i?front.lineTo(px,py):front.moveTo(px,py));front.closePath();
   front.clip('evenodd');draw(front);front.restore()
 }
 const x=body+hand.x,y=hand.y;
 const tilt=posture.roll;
 function leather(paint){g.rotate(tilt);g.scale(1,posture.open);paint()}
 panel(depth+.035,x,y,()=>leather(()=>{
   oval(-.08,.16,.72,.82,'#885635',-.14);oval(0,.02,.53,.56,'#65442e');
   g.strokeStyle='#bc8e62';g.lineWidth=.024;g.beginPath();g.ellipse(-.03,.09,.59,.65,-.16,.2,2.9);g.stroke()
 }));
 panel(depth-.027,x,y,()=>leather(()=>{
   for(let i=0;i<4;i++){const a=-.66+i*.29;oval(a,-.44-.17*Math.sin(i*.88),.18,closed?.30:.49,'#986440',a*.23)}
   oval(.50,-.01,.22,.57,'#a7734c',.42);
   line([.27,-.28],[.49,-.32],'#603c29',.055)
 }));
 const wristX=x+Math.sin(tilt)*.09,wristY=y-Math.cos(tilt)*.09;
 const elbowX=body-.25+(wristX-body)*.38,elbowY=eyeY-.55+(wristY-eyeY+.35)*.38;
 function limb(z,ax,ay,bx,by,color,width){panel(depth+z,ax,ay,()=>line([0,0],[(bx-ax)/.135,(ay-by)/.135],color,width/.135))}
 limb(-.075,wristX,wristY,elbowX,elbowY,'#cf996f',.064);
 limb(-.16,elbowX,elbowY,body-.24,eyeY-.42,'#304940',.098);
 if(right)panel(-.17,right[0],right[1],()=>oval(0,.26,.28,.49,'#d4a27b'));
 g=scene;
}
function compose(now,pos,t,p,reverse=false,right=null){
 sprite.style.visibility='hidden';front.clearRect(0,0,w,h);
 glove(now,pos,right);
 if(pos)drawBall(pos,t,p,reverse);
}
function resolveContact(now){
 if(stage!=='receive')return;
 const event=crossing(now);if(!event)return;contactEvent=event;
 const at=releaseAt+event.arrival*1000;
 const pose=poseAt(at),foot=pose.body,rel={x:pose.x-foot,y:pose.y};
 caught=receive(event,pose);
 total++;
 caught.edgeSign=Math.sign(event.contact[0]-foot-rel.x)||1;
 if(caught.zone==='pocket'||caught.zone==='wrist'){
   hits++;stage='transfer';handReady=at+caught.transfer;
   caught.offset=[event.contact[0]-foot-rel.x,event.contact[1]-rel.y];
   msg.textContent=caught.label+' · '+(caught.fumble?'공을 더듬는 중':'자동으로 공 빼는 중')+' · 전환 중 누르고 놓으면 빠른 송구';
 }else{stage='miss';nextAt=at+1100;msg.textContent=caught.label}
 updateScore()
}
function updateScore(){score.textContent='포구 '+hits+' / '+total+'　리턴 '+returns+' / '+tries;score.prepend(distanceDisplay)}
function frame(real){
 const now=clock(real);if(menuState!=='play'&&running){requestAnimationFrame(frame);return}
 const start=performance.now();const here=feet(now);body=here.x;bodyZ=here.z;updateDistanceDisplay(now);
 const posture=poseAt(now);hand={x:posture.x-body,y:posture.y};lookDown=posture.look;eyeY=1.65-.46*lookDown;viewSin=Math.sin(.89*lookDown);viewCos=Math.cos(.89*lookDown);
 if(running&&(stage==='miss'||stage==='finish')&&now>=nextAt)next(now);
 if(stage==='receive'&&!released&&now>=releaseAt){released=true;releaseAt=now;lastAiRelease=now}
 resolveContact(now);
 if(stage==='transfer'&&now>=handReady){stage='held';msg.textContent='오른손 준비 · 마우스를 누르고 유지해 힘 조절, 놓으면 송구'}
 if(stage==='windup'&&now>=releaseAt){stage='throw';showPitchStats('내 송구',throwPlan.params);msg.textContent='송구 비행 중 · 자동 릴리스'}
 throwPowerPanel.hidden=!['transfer','held','windup'].includes(stage);
 updateThrowCharge(now);
 let t=(now-releaseAt)/1000,pos=null,params=active?.p,reverse=false;
 if(stage==='receive'&&t>=0||stage==='miss'&&t<=active.end){
   pos=position(active,t);
   if(caught?.zone==='edge'){const dt=Math.max(0,t-contactEvent.arrival);pos[0]+=caught.edgeSign*dt*1.8}
 }else if(stage==='throw'&&outgoing){
   reverse=true;params=outgoing.p;const local=position(outgoing,t);
   pos=[-local[0],local[1],targetDistance-local[2]];
   if(t>=outgoing.arrival&&aiReceives(outgoing,partnerReactionMs)||t>=outgoing.end){
     const ok=aiReceives(outgoing,partnerReactionMs);if(ok)returns++;
     msg.textContent=ok?'파트너 포구 · 다음 공':'폭투 · 파트너가 공을 놓쳤어요';
     stage='finish';nextAt=now+(ok?800:1450);updateScore()
   }
   if(t<.085)pos=null;
 }
 g=scene;field();partner(stage==='receive'?t:1);
 let right=null;
 if(['transfer','held','windup'].includes(stage)){
   const blend=stage==='transfer'?Math.max(0,Math.min(1,1-(handReady-now)/caught.transfer)):1;
   const left=[body+hand.x+caught.offset[0],hand.y+caught.offset[1]];
   const bx=left[0]*(1-blend)+(body+.28)*blend,by=left[1]*(1-blend)+1.46*blend;
   if(blend>.1)right=[bx,by];
   pos=[bx,by,posture.z-recoil(now)-.14*blend];t=contactEvent.arrival;params=throwPlan?.params||active.p
 }
 compose(now,pos,t,params,reverse,right);
 if(!diag.hidden)diag.textContent=backend+' · draw '+lastCost.toFixed(2)+' ms / 8.33 · Worker '+(active?.ms||0).toFixed(0)+' ms · 대기 '+queue.length;
 lastCost=performance.now()-start;requestAnimationFrame(frame)
}
requestAnimationFrame(frame);
