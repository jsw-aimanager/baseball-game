'use strict';
const P=BallPhysics,$=id=>document.getElementById(id);
const fields=[['speed','초속 km/h',140,40,180,1],['rpm','회전수 RPM',2400,0,5000,100],['axis','회전축 기울기 °',0,-180,180,1],['gyro','자이로 기울기 °',0,-90,90,1],['phase','초기 위상 °',0,0,360,5],['rx','릴리스 좌우 m',-.5,-2,2,.05],['ry','릴리스 높이 m',1.8,.5,3,.05],['extension','투구판 앞 릴리스 m',1.5,0,3,.05],['tx','목표 좌우 m',0,-2,2,.05],['ty','목표 높이 m',1.2,.1,3,.05],['drag','항력 계수 · 가설',.35,0,.7,.01],['seam','실밥 계수 · 가설',.08,0,.2,.01]];
$('fields').innerHTML=fields.map(([id,label,value,min,max,step])=>`<label>${label}<input id="${id}" type="number" value="${value}" min="${min}" max="${max}" step="${step}"></label>`).join('');
let baseline=null,comparison=null,flight=null,homeShot=null,lastShot=null,elapsed=0,playing=false,paused=false,previous=null,yaw=0,pitch=0,drag=null,videoURL=null,waiting=false,generation=0,videoFrame=0;
let physicsWorker=null,workerReject=null,operationGeneration=0,computeMs=null;
const viewCache=new WeakMap();
function busy(value){for(const id of ['calibrate','base','compare','replay'])$(id).disabled=value;}
const workerHandler=`self.onmessage=function(event){try{const request=event.data,start=performance.now(),P=self.BallPhysics;const angles=request.calibrate?P.solve(request.p):request.angles;const home=P.simulate(request.p,angles);let view=null,viewError=null;try{view=P.simulate(request.p,angles,home.dt,false,request.endZ);}catch(error){viewError=error.message;}self.postMessage({home,view,viewError,computeMs:performance.now()-start});}catch(error){self.postMessage({error:error.message});}};`;
function physicsJob(p,angles,calibrate=false){
  if(physicsWorker){physicsWorker.terminate();physicsWorker=null;workerReject?.(Error('요청 대체'));}
  return new Promise((resolve,reject)=>{
    workerReject=reject;
    const payload={p,angles,calibrate,endZ:-.8+observation().endEye};
    try{
      const url=URL.createObjectURL(new Blob([P.workerSource,workerHandler],{type:'text/javascript'}));
      physicsWorker=new Worker(url);URL.revokeObjectURL(url);
      const worker=physicsWorker;
      physicsWorker.onmessage=event=>{if(physicsWorker!==worker)return;const result=event.data;worker.terminate();physicsWorker=null;workerReject=null;result.error?reject(Error(result.error)):resolve(result);};
      physicsWorker.onerror=()=>{if(physicsWorker!==worker)return;worker.terminate();physicsWorker=null;workerReject=null;reject(Error('물리 Worker 실행 실패. Chrome에서 단일 HTML을 다시 열어 주세요.'));};
      physicsWorker.postMessage(payload);
    }catch(error){workerReject=null;reject(Error('이 브라우저에서 오프라인 Worker를 시작할 수 없습니다. '+error.message));}
  });
}
function remember(result){computeMs=result.computeMs;viewCache.set(result.home,{endZ:-.8+observation().endEye,view:result.view,error:result.viewError});return result.home;}
function stopPlayback(){cancelVideo();playing=false;paused=false;flight=null;homeShot=null;lastShot=null;elapsed=0;}
const video=$('video');
let statusError=false;
function status(message,error=false,fromFrame=false){if(fromFrame&&statusError)return;statusError=error;$('status').textContent=message;$('status').classList.toggle('error',error);}
function inputs(){const p={preset:$('preset').value,seamOn:$('seamOn').checked};for(const [id] of fields){if($(id).value.trim()==='')throw Error('빈 입력 · '+id);p[id]=Number($(id).value);}P.validate(p);return p;}
function comparisonInput(){const key=$('variable').value;if(key==='preset')$('comparisonInput').innerHTML='<label>비교구 방향<select id="compareValue"><option value="two">투심 배치</option><option value="four">포심 배치</option></select></label>';else if(key==='seamOn')$('comparisonInput').innerHTML='<label>비교구 실밥 공력<select id="compareValue"><option value="false">OFF</option><option value="true">ON</option></select></label>';else if(key==='pitch')$('comparisonInput').innerHTML='<label>발사 고도각 변화 °<input id="compareValue" type="number" min="-30" max="30" step="1" value="5"></label>';else{const item=fields.find(f=>f[0]===key);const value=key==='rpm'?3000:90;$('comparisonInput').innerHTML=`<label>비교구 값<input id="compareValue" type="number" min="${item[3]}" max="${item[4]}" step="${item[5]}" value="${value}"></label>`;}}
$('variable').onchange=comparisonInput;comparisonInput();
function cancelVideo(){generation++;if(videoFrame&&video.cancelVideoFrameCallback)video.cancelVideoFrameCallback(videoFrame);videoFrame=0;video.pause();waiting=false;}
async function calibrate(){
  const token=++operationGeneration;stopPlayback();baseline=null;comparison=null;updateMetrics();busy(true);status('목표점 계산 중 · 물리 Worker');
  try{const p=inputs(),result=await physicsJob(p,null,true);if(token!==operationGeneration)return;baseline=remember(result);status(`기준구 계산 완료 · 물리 ${computeMs.toFixed(1)}ms (백그라운드)`);updateMetrics();}
  catch(e){if(token===operationGeneration)status(e.message,true);}
  finally{if(token===operationGeneration)busy(false);}
}
async function createComparison(){
  const token=++operationGeneration;stopPlayback();comparison=null;updateMetrics();
  if(!baseline)throw Error('유효한 기준구를 먼저 계산하세요.');
  const p={...baseline.p},key=$('variable').value,raw=$('compareValue').value;
  if(raw==='')throw Error('비교 값을 입력하세요.');
  const angles=[...baseline.angles];
  if(key==='pitch')angles[1]+=Number(raw)*Math.PI/180;
  else p[key]=key==='preset'?raw:key==='seamOn'?raw==='true':Number(raw);
  P.validate(p);busy(true);status('비교구 계산 중 · 물리 Worker');
  try{const result=await physicsJob(p,angles);if(token!==operationGeneration)return null;comparison=remember(result);updateMetrics();return comparison;}
  finally{if(token===operationGeneration)busy(false);}
}
function videoThreshold(id){
  if(id!==generation||!waiting)return;
  if(video.requestVideoFrameCallback){videoFrame=video.requestVideoFrameCallback((_,metadata)=>{if(id!==generation)return;if(metadata.mediaTime>=Number($('release').value)){waiting=false;elapsed=0;}else videoThreshold(id);});}
}
async function launch(shot,label){
  if(!shot)return;
  let cached=viewCache.get(shot);
  if(!cached||cached.endZ!==-.8+observation().endEye){
    const token=++operationGeneration;busy(true);status('관찰 구간 계산 중 · 물리 Worker');
    try{const result=await physicsJob(shot.p,shot.angles);if(token!==operationGeneration)return;computeMs=result.computeMs;cached={endZ:-.8+observation().endEye,view:result.view,error:result.viewError};viewCache.set(shot,cached);updateMetrics();}
    catch(error){stopPlayback();status(error.message,true);return;}
    finally{if(token===operationGeneration)busy(false);}
  }
  if(!cached.view){stopPlayback();status('홈 통과는 계산됨 · 관찰 종료면 미도달: '+cached.error,true);return;}
  const extended=cached.view;
  cancelVideo();homeShot=shot;flight=extended;lastShot={shot,label};elapsed=0;previous=performance.now();playing=true;paused=false;$('pause').textContent='일시정지';
  if(videoURL){const release=Number($('release').value);if(!Number.isFinite(release)||release<0||(Number.isFinite(video.duration)&&release>=video.duration)){playing=false;status('영상 릴리스 시각이 유효하지 않습니다.',true);return;}
    waiting=true;const id=generation;video.currentTime=0;video.playbackRate=Number($('rate').value);videoThreshold(id);video.play().catch(()=>{if(id===generation){waiting=false;status('영상 재생 실패 · 공만 재생합니다.',true);}});
  }
  status(label+' · '+(videoURL?'영상 릴리스 대기':'비행 시작'));
}
$('calibrate').onclick=calibrate;
$('base').onclick=()=>launch(baseline,'기준구');
$('compare').onclick=async()=>{try{const result=await createComparison();if(result)launch(result,'비교구');}catch(e){status(e.message,true);}};
$('replay').onclick=()=>{if(lastShot)launch(lastShot.shot,lastShot.label);};
$('pause').onclick=()=>{if(!playing)return;paused=!paused;$('pause').textContent=paused?'계속 재생':'일시정지';if(videoURL){if(paused)video.pause();else video.play().catch(()=>{});}};
$('file').onchange=()=>{cancelVideo();playing=false;if(videoURL)URL.revokeObjectURL(videoURL);videoURL=null;const file=$('file').files[0];if(file){videoURL=URL.createObjectURL(file);video.src=videoURL;video.style.display='block';$('videoStatus').textContent=video.requestVideoFrameCallback?'프레임 콜백 동기화 · 손끝 위치 정렬 미구현':'currentTime 대체 동기화 · 낮은 시간 정밀도';}else{video.removeAttribute('src');video.style.display='none';}};
video.onerror=()=>{cancelVideo();playing=false;status('영상 형식을 재생할 수 없습니다.',true);};
video.onended=()=>{if(waiting){cancelVideo();playing=false;status('영상이 릴리스 시각에 도달하지 못했습니다.',true);}};
for(const [id] of fields)$(id).oninput=()=>status('기준구 입력 변경 · 적용하려면 목표점 계산을 누르세요. 비교구는 저장된 기준구를 사용합니다.');
function setupCanvas(id){const c=$(id),dpr=Math.min(devicePixelRatio||1,2),w=c.clientWidth,h=c.clientHeight;if(c.width!==Math.round(w*dpr)||c.height!==Math.round(h*dpr)){c.width=Math.round(w*dpr);c.height=Math.round(h*dpr);}const ctx=c.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);return {ctx,w,h};}
function observation(){
  const read=(id,min,max,fallback)=>{const value=Number($(id).value);return Number.isFinite(value)&&$(id).value!==''?Math.max(min,Math.min(max,value)):fallback;};
  return {eyeHeight:read('eyeHeight',.5,2.2,1.55),fov:read('fov',35,100,55),endEye:read('endEye',.25,.6,.3)};
}
$('inspectPreset').onchange=()=>{$('inspectAngle').value=$('inspectPreset').value;};
$('lookTarget').onclick=()=>{const p=baseline?.p;if(!p)return;const eye=observation();yaw=Math.atan2(p.tx,eye.endEye);pitch=Math.atan2(p.ty-eye.eyeHeight,Math.hypot(p.tx,eye.endEye));};
$('endEye').onchange=()=>{if(lastShot)launch(lastShot.shot,lastShot.label);};
function camera(v){const x=v[0],y=v[1],z=v[2],xx=x*Math.cos(yaw)-z*Math.sin(yaw),zz=x*Math.sin(yaw)+z*Math.cos(yaw);return [xx,y*Math.cos(pitch)-zz*Math.sin(pitch),y*Math.sin(pitch)+zz*Math.cos(pitch)];}
function project(p,w,h){const v=camera([p[0],p[1]-observation().eyeHeight,p[2]+.8]);if(v[2]<.04)return null;const focal=h/(2*Math.tan(observation().fov*Math.PI/360));return [w/2+v[0]*focal/v[2],h/2-v[1]*focal/v[2],focal/v[2]];}
function segment(ctx,a,b,w,h,color,width=1){const p=project(a,w,h),q=project(b,w,h);if(!p||!q)return;ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.stroke();}
const scene=$('scene');scene.onpointerdown=e=>{drag=[e.clientX,e.clientY];scene.setPointerCapture(e.pointerId);};scene.onpointerup=scene.onpointercancel=()=>drag=null;scene.onpointermove=e=>{if(!drag)return;yaw=Math.max(-1,Math.min(1,yaw+(e.clientX-drag[0])*.002));pitch=Math.max(-.7,Math.min(.7,pitch-(e.clientY-drag[1])*.002));drag=[e.clientX,e.clientY];};scene.ondblclick=()=>{yaw=0;pitch=0;};
function updateMetrics(){
  if(!baseline){$('metrics').innerHTML='';$('forces').textContent='';$('optics').textContent='';drawPlots();return;}
  const a=baseline.end,b=comparison?.end;
  const viewA=viewCache.get(baseline)?.view?.end,viewB=comparison?viewCache.get(comparison)?.view?.end:null;
  const row=(name,x,y,d=3)=>({name,x,y,d});
  const rows=[
    row('릴리스 속력 km/h',P.length(baseline.samples[0].v)*3.6,comparison?P.length(comparison.samples[0].v)*3.6:null),
    row('릴리스 전진속도 −vz km/h',-baseline.samples[0].v[2]*3.6,comparison?-comparison.samples[0].v[2]*3.6:null),
    row('목표 대비 좌우 cm',(a.p[0]-baseline.p.tx)*100,b?(b.p[0]-baseline.p.tx)*100:null),
    row('목표 대비 높이 cm',(a.p[1]-baseline.p.ty)*100,b?(b.p[1]-baseline.p.ty)*100:null),
    row('홈 z=0 시각 ms',a.t*1000,b?b.t*1000:null,6),
    row('홈 속력 km/h',P.length(a.v)*3.6,b?P.length(b.v)*3.6:null),
    row('홈 전진속도 −vz km/h',-a.v[2]*3.6,b?-b.v[2]*3.6:null),
    row('홈까지 궤적 거리 m',a.distance,b?b.distance:null,6),
    row('눈앞 관찰 종료 시각 ms',viewA?viewA.t*1000:null,viewB?viewB.t*1000:null,6)
  ];
  const format=(n,d)=>n===null||n===undefined?'—':(Math.abs(n)<.5*10**(-d)?0:n).toFixed(d);
  $('metrics').innerHTML=rows.map(({name,x,y,d})=>`<tr><td>${name}</td><td>${format(x,d)}</td><td>${format(y,d)}</td><td>${format(x===null||y===null?null:y-x,d)}</td></tr>`).join('');
  $('timingNote').textContent='표시 자릿수는 계산값의 정밀도입니다. 수렴 오차·미보정 공력·실측 오차와 구분하세요. 경로 길이만으로 도착 시각을 산출하지 않습니다.';
  drawPlots();
}
function drawPlots(){for(const [id,coordinate] of [['side',1],['top',0]]){
  const {ctx,w,h}=setupCanvas(id);ctx.clearRect(0,0,w,h);
  const flights=[baseline,comparison].filter(Boolean);if(!flights.length)continue;
  let min=Infinity,max=-Infinity;for(const f of flights)for(const s of f.samples){min=Math.min(min,s.p[coordinate]);max=Math.max(max,s.p[coordinate]);}const pad=Math.max(.2,(max-min)*.15);min-=pad;max+=pad;
  ctx.strokeStyle='#3d5757';ctx.strokeRect(32,8,w-42,h-28);ctx.font='11px system-ui';ctx.fillStyle='#b7cbc2';ctx.fillText(max.toFixed(2),0,14);ctx.fillText(min.toFixed(2),0,h-20);ctx.fillText('0',30,h-3);ctx.fillText('18.44',w-40,h-3);
  for(const [i,f] of flights.entries()){ctx.strokeStyle=i?'#ffb47f':'#d0f68c';ctx.lineWidth=2;ctx.beginPath();for(let j=0;j<f.samples.length;j+=8){const s=f.samples[j],x=32+s.p[2]/18.44*(w-42),y=8+(max-s.p[coordinate])/(max-min)*(h-28);if(j===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);}ctx.stroke();}
}}
const meanCache=new WeakMap();
function cachedMean(f){if(!meanCache.has(f))meanCache.set(f,P.meanSeam(f));return meanCache.get(f);}
function formatVector(v){return v.map(n=>n.toFixed(3)).join(', ');}
let lastHud=-Infinity,lastAppearance='';
function frame(now){
  const updateHud=now-lastHud>=100;if(updateHud)lastHud=now;
  const frameStart=performance.now();
  const delta=previous===null?0:(now-previous)/1000;previous=now;
  // Rendering samples a precomputed fixed-step flight. Pause and render FPS cannot alter its physics.
  if(playing&&!paused){const rate=Number($('rate').value);if(videoURL)video.playbackRate=rate;if(waiting){if(!video.requestVideoFrameCallback&&video.currentTime>=Number($('release').value))waiting=false;}else elapsed=Math.min(flight.end.t,elapsed+delta*rate);}
  const observed=flight?observedAt(flight,elapsed):baseline?observedAt(baseline,0):null;
  const {ctx,w,h}=setupCanvas('scene');ctx.fillStyle='#243b3b';ctx.fillRect(0,0,w,h);
  for(let z=0;z<=24;z+=2)segment(ctx,[-8,0,z],[8,0,z],w,h,'#40584f');for(let x=-8;x<=8;x+=2)segment(ctx,[x,0,0],[x,0,24],w,h,'#40584f');
  segment(ctx,[-.3,.01,18.44],[.3,.01,18.44],w,h,'#cbd8cd',4);segment(ctx,[-.216,.01,0],[.216,.01,0],w,h,'#cbd8cd',4);
  if(baseline){const p=baseline.p;segment(ctx,[p.tx-.06,p.ty,0],[p.tx+.06,p.ty,0],w,h,'#cff98c',2);segment(ctx,[p.tx,p.ty-.06,0],[p.tx,p.ty+.06,0],w,h,'#cff98c',2);}
  if(flight&&$('trail').checked&&!waiting){const samples=flight.samples;for(let i=8;i<samples.length&&samples[i].t<=elapsed;i+=8)segment(ctx,samples[i-8].p,samples[i].p,w,h,homeShot===baseline?'#ccef92':'#ffa779',2);}
  if(observed&&!waiting){
    const eye=observation(),center=camera([observed.p[0],observed.p[1]-eye.eyeHeight,observed.p[2]+.8]);
    const focal=h/(2*Math.tan(eye.fov*Math.PI/360));
    const optical=BallRenderer.optics(center,focal);
    const screen=project(observed.p,w,h);
    const drawn=screen?BallRenderer.draw($('ballScene'),observed.q,camera,{center,focal,width:w,height:h,p:(flight||baseline).p,interval:delta,rate:Number($('rate').value),paused:paused||!playing,mode:$('visualMode').value}):null;
    rendererBackend=drawn?.backend||rendererBackend;lastAppearance=drawn?.lod||lastAppearance;
    if(!screen)BallRenderer.clear($('ballScene'));
    const outside=!drawn||screen[0]<0||screen[0]>w||screen[1]<0||screen[1]>h;
    if(updateHud)$('optics').textContent=optical?`눈–공 중심 ${optical.distance.toFixed(3)} m · 각지름 ${(optical.angle*180/Math.PI).toFixed(2)}° · 중심 정렬 시 지름 ${optical.centerDiameter.toFixed(1)} px · ${outside?'시야 밖 · 마우스로 따라보세요.':'관찰 중'} · 종료면 눈 앞 ${eye.endEye.toFixed(2)} m · 외관 ${lastAppearance}`:'근접 안전 영역 또는 시야 뒤 · 관찰 표시 생략';
  }
  if(!observed||waiting)BallRenderer.clear($('ballScene'));
  document.querySelector('.inspection').style.display=$('inspection').checked?'block':'none';
  if(observed&&$('inspection').checked){const inspect=$('inspect'),iw=inspect.clientWidth,ih=inspect.clientHeight;const a=Number($('inspectAngle').value)*Math.PI/180||0;const view=v=>[v[0]*Math.cos(a)+v[2]*Math.sin(a),v[1],-v[0]*Math.sin(a)+v[2]*Math.cos(a)];BallRenderer.draw(inspect,observed.q,view,{scale:Math.min(iw,ih)*.42/P.R});if(updateHud)$('rotation').textContent=`${(flight||baseline).p.rpm} RPM · t=${(observed.t*1000).toFixed(3)}ms`;}
  if(observed){const current=homeShot||baseline,mean=cachedMean(current);if(updateHud)$('forces').textContent=`순시 힘 N (x,y,z) · 항력 [${formatVector(observed.f.drag)}] · Magnus [${formatVector(observed.f.magnus)}] · 실밥 [${formatVector(observed.f.seam)}] / 비행 평균 실밥 [${formatVector(mean)}]`;
    if(flight){const name=lastShot?.label||'투구';if(updateHud||playing&&elapsed>=flight.end.t)status(`${name} · ${waiting?'영상 릴리스 대기':(observed.t*1000).toFixed(3)+' / '+(flight.end.t*1000).toFixed(3)+' ms · 홈 '+(homeShot.end.t*1000).toFixed(6)+' ms'} · ${paused?'정지':elapsed>=flight.end.t?'관찰 종료 (포구 판정 없음)':'재생'} · 실제 공 직경 73.2mm`,false,true);if(elapsed>=flight.end.t){playing=false;video.pause();}}
  }
  recordFrame(now,performance.now()-frameStart);
  requestAnimationFrame(frame);
}
// Read-only debugging snapshot also supports reproducible verification without changing the simulation.
window.Lab={get computeMs(){return computeMs;},get appearance(){return lastAppearance;},get rendererBackend(){return rendererBackend;},get flight(){return flight;},get baseline(){return baseline;},get comparison(){return comparison;},get elapsed(){return elapsed;},get playing(){return playing;},get paused(){return paused;}};
const observationCache=new WeakMap();
function observedAt(f,t){const cached=observationCache.get(f);if(cached?.t===t)return cached.value;const value=P.at(f,t);observationCache.set(f,{t,value});return value;}
let rendererBackend='초기화 중',diagnosis=null,lastDiagnosis=null;
function quantile(values,p){const sorted=[...values].sort((a,b)=>a-b);return sorted[Math.floor((sorted.length-1)*p)]||0;}
function recordFrame(now,cost){
  if(!diagnosis)return;
  if(document.hidden){$('diagnostics').textContent='탭이 숨겨져 진단을 중단했습니다.';diagnosis=null;return;}
  if(diagnosis.previous!==null)diagnosis.intervals.push(now-diagnosis.previous);
  diagnosis.previous=now;diagnosis.costs.push(cost);
  if(now-diagnosis.start<5000)return;
  let run=0,maxRun=0,over=0;for(const dt of diagnosis.intervals){if(dt>1000/120){over++;maxRun=Math.max(maxRun,++run);}else run=0;}
  const intervals=diagnosis.intervals,costs=diagnosis.costs;
  lastDiagnosis={backend:rendererBackend,frames:intervals.length,rafMs:{p50:quantile(intervals,.5),p95:quantile(intervals,.95),p99:quantile(intervals,.99)},submitMs:{p50:quantile(costs,.5),p95:quantile(costs,.95),p99:quantile(costs,.99)},overBudget:over,longestRun:maxRun,rafFps:1000*intervals.length/intervals.reduce((a,b)=>a+b,0),physicsMs:computeMs};
  const r=lastDiagnosis;$('diagnostics').textContent=`${r.backend} · rAF 평균 ${r.rafFps.toFixed(1)}fps (표시 완료 측정 아님) · rAF p50/p95/p99 ${r.rafMs.p50.toFixed(2)}/${r.rafMs.p95.toFixed(2)}/${r.rafMs.p99.toFixed(2)}ms · JS/GL 제출 ${r.submitMs.p50.toFixed(2)}/${r.submitMs.p95.toFixed(2)}/${r.submitMs.p99.toFixed(2)}ms · 8.33ms 초과 ${over}/${intervals.length}, 최장 연속 ${maxRun}. GPU 완료 시간·모니터 120Hz 달성은 별도 확인하세요.`;diagnosis=null;
}
$('diagnose').onclick=()=>{diagnosis={start:performance.now(),previous:null,intervals:[],costs:[]};$('diagnostics').textContent='5초 진단 중 · 근접 재생과 재투구도 시험하세요.';};
window.Lab.diagnosis=()=>lastDiagnosis;
$('referenceCheck').onclick=()=>{
  const button=$('referenceCheck');button.disabled=true;$('referenceResult').textContent='고정 속도·횡백스핀 한 회전 평균 계산 중';
  const url=URL.createObjectURL(new Blob([P.workerSource,'self.onmessage=function(){self.postMessage(BallPhysics.referenceLift());};'],{type:'text/javascript'}));
  const worker=new Worker(url);URL.revokeObjectURL(url);
  worker.onmessage=event=>{worker.terminate();button.disabled=false;const r=event.data;$('referenceResult').textContent=`CL MAE ${r.mae.toFixed(5)} · 자료 대조 지표 ${r.normalizedAgreement.toFixed(1)}/100 (100×[1−합계 절대오차/합계 관측CL], 8점 동일 가중). 궤적 정확도 점수가 아닙니다. `+r.rows.map(row=>`${row.S.toFixed(2)} ${row.preset==='two'?'2':'4'}심: 관측 ${row.observed.toFixed(2)} / 모델 ${row.predicted.toFixed(3)}`).join(' · ');};
  worker.onerror=()=>{worker.terminate();button.disabled=false;$('referenceResult').textContent='자료 대조 Worker 실행 실패';};worker.postMessage({});
};
calibrate();requestAnimationFrame(frame);
