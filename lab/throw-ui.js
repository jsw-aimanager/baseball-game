/* Small throwing-only view. Existing receiving/A-B/human modes use their original path. */
(function(){
'use strict';const T=ThrowPhysics,P=BallPhysics,el=id=>document.getElementById(id),canvas=el('scene');
const panel=document.createElement('section');panel.id='throwPanel';panel.hidden=true;panel.innerHTML='<h2>내가 던지는 궤적</h2><label>송구 세기<input id="throwPower" type="number" min="0.4" max="1" step="0.05" value="0.85"></label><label>제구 숙련 %<input id="throwSkill" type="number" min="0" max="100" step="5" value="70"></label><button id="throwOnce" type="button">자동 송구</button><details><summary>변동 디버그</summary><label>재현 시드<input id="throwSeed" type="text" value="throw-02" maxlength="64"></label><small id="throwDebug"></small></details><label>디버그 궤적<input id="throwTrail" type="checkbox"></label><small>중앙 십자는 공칭 발사 방향입니다. 중력 낙차는 그대로이며 탄착 자동 조준은 없습니다. 회전/실밥/공력은 아래 기존 설정을 사용합니다. 목표 좌표는 결과 비교 기준일 뿐입니다.</small><small>절차적 팔·디딤·속도 배율은 미보정 게임 근사입니다. 세기·방향·변동은 클릭 시 고정합니다. 숙련이 높을수록 각도·cm·RPM별 오차가 작아집니다.</small>';
el('mode').parentElement.after(panel);
const foreground=document.createElement('canvas');foreground.id='throwArms';foreground.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none';document.querySelector('.view').append(foreground);
const help=document.createElement('div');help.id='throwHelp';help.hidden=true;help.style.cssText='position:absolute;right:12px;top:12px;max-width:280px;background:#102024df;padding:10px;font-size:14px;pointer-events:none;line-height:1.6';help.textContent='마우스로 방향 · 화면 클릭 또는 자동 송구\n준비·스텝·릴리스는 자동 · Space 불필요\n재투구=같은 공 · 새 클릭=새 변동';help.style.whiteSpace='pre-line';document.querySelector('.view').append(help);
let pending=null,nextSequence=1,heldParams=null,holding=false,stepMs=null,snapshot=null,local=null,full=null,worker=null,epoch=0,clock=null,time=0,paused=false,firstVisible=null,firstVisibleWall=null,playStart=null,replaying=false,lastNow=0;
let aim={yaw:0,pitch:.025},lastSnapshot=null,workerMs=null,armPose=null;
const active=()=>el('mode').value==='throw';
function settings(){const p={speed:140,rx:0,ry:1.8,extension:0,tx:Number(el('tx').value)||0,ty:el('ty').value===''?1.2:Number(el('ty').value),preset:el('preset').value,seamOn:el('seamOn').checked};for(const key of ['rpm','axis','gyro','phase','drag','seam']){if(el(key).value.trim()==='')throw Error('빈 회전/공력 설정 · '+key);p[key]=Number(el(key).value);}P.validate(p);return p;}

const oldMode=el('mode').onchange;
function cancelWorker(){epoch++;worker?.terminate();worker=null;}
function modeChanged(){
 cancelWorker();pending=null;holding=false;stepMs=null;snapshot=null;local=null;full=null;time=0;clock=null;firstVisible=null;paused=false;
 for(const id of ['speed','rx','ry','extension','eyeHeight','endEye','inspection','inspectPreset','inspectAngle'])el(id).closest('label').hidden=active();el('lookTarget').hidden=active();el('file').closest('details').hidden=active();el('video').style.display=active()?'none':(videoURL?'block':'none');
 if(active()){document.querySelector('.caption').textContent='던지는 사람 시점 · 실제 크기 · 조준 역산 없음';invalidateHuman();modeUI();el('experimentControls').hidden=true;el('calibrate').hidden=true;for(const id of ['base','compare','humanThrow'])el(id).hidden=true;document.querySelector('.metrics table').hidden=true;el('timingNote').hidden=true;document.querySelector('.plots').hidden=true;panel.hidden=false;help.hidden=false;el('status').textContent='세기·방향을 정한 뒤 화면 클릭 또는 자동 송구를 누르세요.';}
 else{document.querySelector('.caption').textContent='받는 사람 시점 · 실물 크기 · 18.44m 기준';el('calibrate').hidden=false;document.querySelector('.plots').hidden=false;panel.hidden=true;help.hidden=true;foreground.getContext('2d').clearRect(0,0,foreground.width,foreground.height);oldMode();}
}
el('mode').onchange=modeChanged;
function startFlight(s,replay=false){
 cancelWorker();snapshot=s;lastSnapshot=s;local=T.runner(s);full=null;time=0;clock=replay?performance.now():s.releaseMs;paused=false;firstVisible=null;firstVisibleWall=null;playStart=clock;replaying=replay;workerMs=null;el('pause').textContent='일시정지';
 const id=epoch;
 try{const url=URL.createObjectURL(new Blob([P.workerSource,T.workerSource,'self.onmessage=e=>{const start=performance.now();try{self.postMessage({flight:ThrowPhysics.run(e.data),ms:performance.now()-start});}catch(error){self.postMessage({error:error.message});}};'],{type:'text/javascript'}));worker=new Worker(url);URL.revokeObjectURL(url);
 worker.onmessage=e=>{if(id!==epoch)return;worker.terminate();worker=null;if(e.data.error){el('status').textContent='Worker 오류 · 동일 고정 간격 적분으로 계속 표시: '+e.data.error;return;}full=e.data.flight;workerMs=e.data.ms;};worker.onerror=()=>{if(id!==epoch)return;worker?.terminate();worker=null;};worker.postMessage(s);
 }catch(_){worker=null;}
}
function eventCapture(type,handler){canvas.addEventListener(type,e=>{if(!active())return;e.stopImmediatePropagation();handler(e);},true);}
function automaticThrow(){
 if(!active())return;
 try{const p=settings(),power=Number(el('throwPower').value),skill=Number(el('throwSkill').value),seed=el('throwSeed').value,start=performance.now();
  if(el('throwPower').value.trim()===''||el('throwSkill').value.trim()==='')throw Error('세기·숙련을 입력하세요.');
  const candidate=ThrowAuto.plan(p,{...aim},power,skill,seed,nextSequence,start);
  cancelWorker();nextSequence++;pending=candidate;heldParams={...p};holding=true;stepMs=candidate.stepMs;snapshot=null;local=null;full=null;clock=null;time=0;firstVisible=null;paused=false;
  el('status').textContent='자동 준비 → 스텝 → 가속 → 릴리스';
 }catch(error){el('status').textContent=error.message;}
}
el('throwOnce').onclick=automaticThrow;el('throwSeed').oninput=()=>{nextSequence=1;};
eventCapture('pointerdown',e=>{if(e.button!==0)return;canvas.focus();automaticThrow();});
eventCapture('pointermove',e=>{const r=canvas.getBoundingClientRect();aim={yaw:Math.max(-.75,Math.min(.75,(e.clientX-r.left-r.width/2)/r.width*1.3)),pitch:Math.max(-.65,Math.min(.65,-(e.clientY-r.top-r.height/2)/r.height*.85+.025))};});
eventCapture('pointerup',()=>{});eventCapture('pointercancel',()=>{});eventCapture('dblclick',()=>{});
canvas.addEventListener('keydown',e=>{if(!active()||e.code!=='Space')return;e.preventDefault();e.stopImmediatePropagation();},true);
el('replay').addEventListener('click',e=>{if(!active())return;e.stopImmediatePropagation();if(lastSnapshot){pending=null;holding=false;startFlight(lastSnapshot,true);}},true);
el('pause').addEventListener('click',e=>{if(!active())return;e.stopImmediatePropagation();if(snapshot){paused=!paused;clock=performance.now();el('pause').textContent=paused?'계속 재생':'일시정지';}},true);
function viewVector(v){const c=Math.cos(aim.yaw),s=Math.sin(aim.yaw),cp=Math.cos(aim.pitch),sp=Math.sin(aim.pitch);return [v[0]*c+v[2]*s,-v[0]*s*sp+v[1]*cp+v[2]*c*sp,v[0]*s*cp+v[1]*sp-v[2]*c*cp];}
function render(now){
 const frameStart=performance.now(),interval=lastNow?Math.min(.1,(now-lastNow)/1000):0;lastNow=now;if(pending&&now>=pending.releaseMs){const ready=pending;pending=null;holding=false;startFlight(ready);}const {ctx,w,h}=setupCanvas('scene'),focal=h/(2*Math.tan(observation().fov*Math.PI/360));
 if(snapshot&&clock!==null){if(!paused)time+=(now-clock)/1000*Number(el('rate').value);clock=now;}
 const phase=holding?(stepMs===null?-1:(now-stepMs)/420):snapshot?snapshot.phase+time/.42:-1;
 const shot=snapshot||pending;armPose=T.pose(phase,shot?shot.aim:aim);if(shot?.error){armPose.hand=P.add(armPose.hand,shot.error.positionM);armPose.elbow=P.add(armPose.elbow,P.scale(shot.error.positionM,.5));}const eye=armPose.eye;
 const world=p=>viewVector(P.add(p,P.scale(eye,-1))),projectWorld=p=>{const v=world(p);return v[2]>.04?[w/2+v[0]*focal/v[2],h/2-v[1]*focal/v[2],focal/v[2],v[2]]:null;};
 ctx.fillStyle='#243b3b';ctx.fillRect(0,0,w,h);
 function line(a,b,color,width=1){const x=projectWorld(a),y=projectWorld(b);if(!x||!y)return;ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(x[0],x[1]);ctx.lineTo(y[0],y[1]);ctx.stroke();}
 for(let z=0;z<=24;z+=2)line([-8,0,z],[8,0,z],'#40584f');for(let x=-8;x<=8;x+=2)line([x,0,0],[x,0,24],'#40584f');
 line([-.216,.01,0],[.216,.01,0],'#dce5d9',4);line([-.3,.01,18.44],[.3,.01,18.44],'#dce5d9',4);
 ctx.strokeStyle='#d5e7c5';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(w/2-7,h/2);ctx.lineTo(w/2+7,h/2);ctx.moveTo(w/2,h/2-7);ctx.lineTo(w/2,h/2+7);ctx.stroke();
 let f=null,observed=null;if(snapshot){f=full||local.tick(time+T.DT);if(f.reason)time=Math.min(time,f.end.t);observed=P.at(f,time);}else if(holding)observed={p:armPose.hand,q:pending?pending.initial.q:P.initial(heldParams),t:0};
 if(f&&el('throwTrail').checked)for(let i=10;i<f.samples.length&&f.samples[i].t<=time;i+=10)line(f.samples[i-10].p,f.samples[i].p,'#efd18b',1);
 const bp=observed?projectWorld(observed.p):null;if(bp){BallRenderer.draw(el('ballScene'),observed.q,viewVector,{center:world(observed.p),focal,width:w,height:h,p:snapshot?snapshot.params:heldParams,interval,rate:Number(el('rate').value),paused:paused||!snapshot,mode:el('visualMode').value});}else BallRenderer.clear(el('ballScene'));
 const dpr=Math.min(devicePixelRatio||1,2);if(foreground.width!==Math.round(w*dpr)||foreground.height!==Math.round(h*dpr)){foreground.width=Math.round(w*dpr);foreground.height=Math.round(h*dpr);}const a=foreground.getContext('2d');a.setTransform(dpr,0,0,dpr,0,0);a.clearRect(0,0,w,h);
 const grip=P.add(armPose.hand,[0,-.035,.012]),hp=projectWorld(grip);
 function limb(p,q,r,color){const x=projectWorld(p),y=projectWorld(q);if(!x||!y)return;const depth=(x[3]+y[3])/2;if(bp&&depth>bp[3]+P.R)return;a.strokeStyle=color;a.lineWidth=Math.min(180,r*(x[2]+y[2]));a.lineCap='round';a.beginPath();a.moveTo(x[0],x[1]);a.lineTo(y[0],y[1]);a.stroke();}
 limb(armPose.shoulder,armPose.elbow,.05,'#456c7b');limb(armPose.elbow,grip,.043,'#b99071');limb(grip,P.add(grip,[.025,.005,0]),.047,'#cba487');
 const fp=projectWorld(armPose.foot);if(fp){a.fillStyle='#24313a';a.fillRect(fp[0]-fp[2]*.06,fp[1]-fp[2]*.03,fp[2]*.12,fp[2]*.06);}
 const onScreen=bp&&bp[0]>0&&bp[0]<w&&bp[1]>0&&bp[1]<h;
 const occluded=bp&&hp&&hp[3]<bp[3]&&Math.hypot(bp[0]-hp[0],bp[1]-hp[1])+P.R*bp[2]<.047*hp[2];
 if(snapshot&&firstVisible===null&&onScreen&&!occluded&&P.R*bp[2]*2>=1){firstVisible=time;firstVisibleWall=now-playStart;}
 document.querySelector('.inspection').style.display='none';el('forces').textContent='송구 프록시 · 공력·실밥 계수 및 팔 속도 배율 미보정 · 실제 전신 모캡/포구 없음';
 if(snapshot&&f){const v=snapshot.initial.v,speed=P.length(v)*3.6,angle=Math.atan2(v[1],Math.hypot(v[0],v[2]))*180/Math.PI,ended=f.reason&&time>=f.end.t;const end=f.end;
 el('status').textContent=`${replaying?'같은 공 리플레이':'손에서 물리 분리'} · ${speed.toFixed(1)}km/h · 고도각 ${angle.toFixed(1)}° / 방향 ${(Math.atan2(v[0],-v[2])*180/Math.PI).toFixed(1)}° · ${snapshot.params.rpm.toFixed(0)}RPM · ${(Math.min(time,end.t)*1000).toFixed(1)}ms`;
 el('optics').textContent=`자동 릴리스 시각 ${snapshot.releaseMs.toFixed(2)}ms · 첫 가시 ${firstVisible===null?'아직 시야/가림/픽셀 조건 미충족':(firstVisible*1000).toFixed(1)+'ms / 화면 '+firstVisibleWall.toFixed(1)+'ms (가시 근사)'} · 0.1초 강제 지연 없음 · Worker ${workerMs===null?'계산 중/고정 간격 직접 적분':workerMs.toFixed(1)+'ms'} · ${ended?(f.reason==='home'?`홈 통과 ${end.t.toFixed(4)}s · 기준점 편차 x=${((end.p[0]-snapshot.reference.x)*100).toFixed(1)} y=${((end.p[1]-snapshot.reference.y)*100).toFixed(1)}cm`:`${f.reason==='ground'?'지면 접촉':'4초 종료'} · 홈 미도달`):'비행'} · 공 지름 73.2mm`;
 }else el('optics').textContent='클릭 시 공칭 세기·방향을 고정하고, 릴리스 변수 오차를 한 번만 적용합니다. 탄착 역산/중력 자동 보정은 없습니다.';
 if(snapshot?.error)el('throwDebug').textContent=`#${snapshot.sequence} · 속도 ${snapshot.error.speedPercent.toFixed(2)}% · RPM ${snapshot.error.rpm.toFixed(1)} · 방향 ${snapshot.error.yawDeg.toFixed(2)}/${snapshot.error.pitchDeg.toFixed(2)}° · 위치 ${snapshot.error.positionM.map(x=>(x*100).toFixed(2)).join('/')}cm · 축 ${snapshot.error.axisDeg.toFixed(2)}/${snapshot.error.gyroDeg.toFixed(2)}°`;
 recordFrame(now,performance.now()-frameStart);requestAnimationFrame(frame);
}
window.ThrowLab={active,frame:render,get pending(){return pending;},get nextSequence(){return nextSequence;},get snapshot(){return snapshot;},get flight(){return full;},get elapsed(){return time;},get firstVisible(){return firstVisible;},get firstVisibleWall(){return firstVisibleWall;},get holding(){return holding;},get aim(){return {...aim};},get pose(){return armPose;}};
})();
