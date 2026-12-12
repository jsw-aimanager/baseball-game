// The input is the speed at full effort. The engine limit is independent.
const releaseSpeedLimit=180;
const partnerEffort=.82;
const pitchCounts={player:0,partner:0};
const controlFields=[
 ['gain','종합 게인',1,2,.1],
 ['speed','구속 km/h',5,25,.1],['rpm','회전수 RPM',165,1200,1],
 ['x','손 X · 오른쪽 cm',0,2,.1],['y','손 Y · 위 cm',0,2,.1],
 ['z','손 Z · 전방 cm',0,2,.1],['yaw','발사 좌우 °',0,15,.1],
 ['elevation','발사 상하 °',0,15,.1],['phase','실밥 위상',0,180,1],
 ['axis','회전축 방향',0,90,.1],['gyro','자이로 기울기',0,90,.1]
];
const controlPanel=document.createElement('details');
controlPanel.style.cssText='margin-top:14px;font-size:13px;line-height:1.55';
controlPanel.innerHTML='<summary><span>제구 설정 · 나와 파트너</span> · ±최대 편차</summary><p>개발용 잠정값입니다. 게인 1은 표시 폭 그대로, 2는 오차 없음, 0은 두 배입니다. 구속은 세기별 평균에 편차를 더하며 1~180km/h에서 제한됩니다. 양 끝에서는 실제 평균이 달라질 수 있습니다.</p><p>실밥 위상은 출발할 때의 공 방향입니다. 회전축 방향은 송구 기준 좌우·상하 평면에서 축이 도는 각도이고 자이로 기울기는 축이 그 평면을 벗어나는 각도입니다. 손 XYZ는 몸 기준 목표이며 실제 위치는 보이는 손이 결정합니다.</p>';
pitchSettingsPanel.after(controlPanel);
const migrationNote=document.createElement('p');
controlPanel.append(migrationNote);
const controlId=(side,k)=>document.getElementById('control-'+side+'-'+k);
for(const side of Object.keys(pitchCounts)){
 const group=document.createElement('details');
 group.innerHTML='<summary>'+(side==='player'?'내 제구':'파트너 제구')+'</summary><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px"></div>';
 const aimBox=document.createElement('fieldset');
 aimBox.style.cssText='margin:10px 0;padding:10px;border:1px solid #8195a5;border-radius:8px;min-width:0';
 aimBox.innerHTML='<legend>조준 기준 · 오프셋(cm)</legend><small>'+
  (side==='player'?'수동 시선 앞 10m 평면 기준입니다. 상대 위치와 무관합니다.':'받는 사람이 서 있을 때의 가슴 중앙 기준입니다. 웅크려도 바뀌지 않습니다.')+
  ' 던지는 사람 기준 오른쪽과 위가 +입니다. 기준 이동에는 게인이 적용되지 않습니다.</small>';
 for(const [key,label,min] of [['rightCm','좌우 기준 · 오른쪽 +',-200],['upCm','상하 기준 · 위 +',-200],['radiusCm','조준 오차 반경(cm)',0]]){
  if(!min)aimBox.insertAdjacentHTML('beforeend','<p>조준 오차</p><small>게인 1에서 지정한 원판 안에 면적 기준으로 균일하게 한 번 뽑습니다. 게인 2는 0, 게인 0은 반경 두 배입니다.</small>');
  const el=document.createElement('label');el.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:6px';
  el.innerHTML=label+'<input type="number" style="width:34%" step="0.1" min="'+min+'" max="200" value="0" id="control-'+side+'-'+key+'">';
  aimBox.append(el);
 }
 const reset=document.createElement('button');
 reset.type='button';reset.id='reset-aim-'+side;reset.textContent='조준 기준과 반경 기본값 복원';
 reset.onclick=()=>{for(const input of aimBox.querySelectorAll('input'))input.value='0';persistControls()};
 aimBox.append(reset);
 const grid=group.querySelector('div');
 grid.before(aimBox);
 grid.insertAdjacentHTML('beforebegin','<p>릴리스 · ±최대 편차</p><small>조준 후 손에서 생기는 별도 오차입니다. 조준 반경과 발사각 편차는 기본 0입니다. 두 값을 함께 켜면 모두 적용됩니다.</small>');
 for(const [k,name,value,max,step] of controlFields){
  const label=document.createElement('label');
  label.style.cssText='display:block;min-width:0';
  const angular=['axis','phase','gyro'].includes(k);
  const title=k==='gain'?name:(angular?name+' 편차':name)+' ±';
  label.innerHTML=title+'<input aria-label="'+(side==='player'?'내 ':'파트너 ')+title+'" style="width:'+(angular?'70%':'100%')+';box-sizing:border-box" type="number" min="0" max="'+max+'" step="'+step+'" value="'+value+'" id="control-'+side+'-'+k+'">'+(angular?'°':'');
  if(k==='gain')aimBox.before(label);else grid.append(label);
 }
 if(side==='player'){
  const opt=document.createElement('label');
  opt.innerHTML='<input type="checkbox" id="control-player-edit"> 편집한 그립에도 위상 오차 적용 (기본 해제 시 편집 방향 그대로)';
  group.append(opt);
 }
 controlPanel.append(group);
}
const storageNote=document.createElement('small');
controlPanel.append(storageNote);
const storeKey='catch08.control.2';
const fields=[...controlPanel.querySelectorAll('input'),...pitchSettingControls,...Object.keys(pitchCounts).map(s=>document.getElementById('pitch-'+s+'-preset'))];
function persistControls(){
 try{
  localStorage.setItem(storeKey,JSON.stringify(Object.fromEntries(fields.map(f=>[f.id,f.type==='checkbox'?f.checked:f.value]))));
  storageNote.textContent='이 브라우저에 저장했습니다.';
 }catch{storageNote.textContent='저장 불가 · 현재 창에서만 적용됩니다.'}
}
let restored={};
try{
 const current=localStorage.getItem(storeKey);
 const legacy=current===null && localStorage.getItem('catch08.control.1');
 restored=JSON.parse(current||legacy||'{}')||{};
 if(legacy){
  const changed=[];
  for(const side of Object.keys(pitchCounts)){
   for(const [key,prior] of Object.entries({phase:180,axis:16,gyro:13})){
    const id='control-'+side+'-'+key;
    if(Number(restored[id])===prior){
     restored[id]='0';changed.push(prior);
     if(key==='phase' && side==='player')restored['control-player-edit']=false;
    }
   }
  }
  if(changed.length)migrationNote.textContent='이전 설정에서 기본값과 같은 각도 편차('+[...new Set(changed)].join('°, ')+'°)는 직접 설정했는지 구분할 수 없어 0°로 열었습니다. 필요한 편차는 다시 입력하세요. 이전 저장본은 유지합니다.';
 }
}catch{storageNote.textContent='현재 창에서만 적용됩니다.'}
for(const f of fields){
 const v=restored[f.id];
 if(f.type==='checkbox')f.checked=v===true;
 else if(typeof v==='string'&&v!==''){
  const old=f.value;f.value=v;if(!f.value||!f.validity.valid)f.value=old;
 }
 f.addEventListener('change',()=>{
  if(f.type==='number'&&!f.validity.valid||f.type==='number'&&!f.value)f.value=f.defaultValue||f.min;
  persistControls();
 });
}
for(const side of Object.keys(pitchCounts)){
 const field=document.getElementById('pitch-'+side+'-speed');
 const note=document.createElement('small');
 note.style.cssText='display:block;line-height:1.45';
 const update=()=>{
  const speed=field.valueAsNumber;
  note.textContent=field.value && field.validity.valid ?
   (side==='partner'?'현재 82% 세기 평균 '+(speed*partnerEffort).toFixed(1):'40~100% 세기 평균 '+(speed*.4).toFixed(1)+'~'+speed)+' km/h':'';
 };
 field.after(note);field.addEventListener('input',update);update();
}
function conditions(side,power){
 const index=2*++pitchCounts[side]-(side==='partner'?1:0);
 const s=settings(side),p=pitchConditions(sessionSeed^(side==='player'?0x6273:0),index,true,false,{...s,speed:100,rpm:1500});
 const c=Object.fromEntries(controlFields.map(([k,,def,max])=>{
  const input=controlId(side,k);
  return [k,input.value===''?def:T.MathUtils.clamp(input.valueAsNumber,0,max)];
 }));
 // Take a single signed drive and spin draw from the existing pattern at
 // interior reference values so its old clamps cannot bias the sample.
 // The UI mean, power and half-width are applied once below.
 const speedUnit=T.MathUtils.clamp((p.speed-100)/5,-1,1);
 const rpmUnit=T.MathUtils.clamp((p.rpm-1500)/165,-1,1);
 const noise=k=>HumanPitch.triangular(HumanPitch.random(String(sessionSeed),index,k));
 const error=(key,u=noise(key))=>(2-c.gain)*c[key]*u;
 const signed=x=>T.MathUtils.euclideanModulo(x+180,360)-180;
 const nominal={speed:s.speed*power,rpm:s.rpm,axis:s.axis,gyro:s.gyro,phase:s.phase};
 const edited=side==='player'&&gripEditor.edited();
 const phaseDelta=edited&&!controlId(side,'edit').checked?0:
  error('phase');
 const requestedSpeed=nominal.speed+error('speed',speedUnit);
 p.speed=T.MathUtils.clamp(requestedSpeed,1,releaseSpeedLimit);
 p.rpm=T.MathUtils.clamp(s.rpm+error('rpm',rpmUnit),0,5500);
 p.axis=!c.axis||c.gain===2?s.axis:signed(s.axis+error('axis'));
 p.gyro=T.MathUtils.clamp(s.gyro+error('gyro'),-90,90);
 p.phase=phaseDelta===0?s.phase:T.MathUtils.euclideanModulo(s.phase+phaseDelta,360);
 if(edited){nominal.phase=null;p.phase=0} // Actual quaternion uses the saved hand-local orientation.
 const handCm=['x','y','z'].map(k=>error(k));
 const aimSettings=Object.fromEntries(['rightCm','upCm','radiusCm'].map(k=>{
  const el=controlId(side,k);
  return [k,T.MathUtils.clamp(el.valueAsNumber||0,+el.min,+el.max)];
 }));
 p.control={index,aimSettings,gain:c.gain,power,requestedSpeed,speedLimited:requestedSpeed!==p.speed,nominal,sampled:{speed:p.speed,rpm:p.rpm,axis:p.axis,gyro:p.gyro,
  phase:edited?null:p.phase,phaseDelta,handCm,yaw:error('yaw'),elevation:error('elevation')},edited};
 p.ground=false;p.seamOn=true;p.aeroModel=aeroModelSelect.value;p.seam=Math.max(.001,p.seam);
 return p;
}
function directed(dir,p){
 const sample=p.control.sampled;
 if(!sample.yaw&&!sample.elevation)return dir;
 const yaw=Math.atan2(dir.x,-dir.z)+T.MathUtils.degToRad(sample.yaw);
 const el=T.MathUtils.clamp(Math.asin(dir.y)+T.MathUtils.degToRad(sample.elevation),-Math.PI/2,Math.PI/2);
 return dir.set(Math.sin(yaw)*Math.cos(el),Math.sin(el),-Math.cos(yaw)*Math.cos(el));
}
function editedWorld(frame,action){
 const q=gripEditor.world(frame),snap=action?.snapshot;
 const delta=snap?.params.control?.sampled.phaseDelta;
 if(!q||!delta)return q;
 const axis=V(snap.w);
 if(!axis.lengthSq())axis.set(1,0,0);
 return new T.Quaternion().setFromAxisAngle(axis.normalize(),T.MathUtils.degToRad(delta))
  .multiply(new T.Quaternion(...q)).normalize().toArray();
}
