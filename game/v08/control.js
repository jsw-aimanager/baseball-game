// Signed half widths. The old release and skill draws provide the neutral pattern.
const pitchCounts={player:0,partner:0};
const controlFields=[
 ['gain','종합 게인',1,2,.1],
 ['speed','구속 km/h',5,25,.1],['rpm','회전수 RPM',165,1200,1],
 ['x','손 X · 오른쪽 cm',0,2,.1],['y','손 Y · 위 cm',0,2,.1],
 ['z','손 Z · 전방 cm',0,2,.1],['yaw','발사 좌우 °',0,15,.1],
 ['elevation','발사 상하 °',0,15,.1],['phase','실밥 위상 °',180,180,1],
 ['axis','회전축 °',16,90,.1],['gyro','자이로 °',13,90,.1]
];
const controlPanel=document.createElement('details');
controlPanel.style.cssText='margin-top:14px;font-size:13px;line-height:1.55';
controlPanel.innerHTML='<summary>제구 설정 · 나와 파트너</summary><p>개발용 잠정값입니다. 게인 1은 기본, 2는 오차 없음, 0은 폭 두 배입니다. 각 항목은 게인 1에서의 최대 ±폭입니다. 구속 상한과 관절 가동 범위에서 제한됩니다. XYZ는 몸 기준 손 목표이며 실제 위치는 보이는 손이 결정합니다.</p>';
pitchSettingsPanel.before(controlPanel);
const controlId=(side,k)=>document.getElementById('control-'+side+'-'+k);
for(const side of Object.keys(pitchCounts)){
 const group=document.createElement('details');
 group.innerHTML='<summary>'+(side==='player'?'내 제구':'파트너 제구')+'</summary><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px"></div>';
 for(const [k,name,value,max,step] of controlFields){
  const label=document.createElement('label');
  label.style.cssText='display:block;min-width:0';
  label.innerHTML=name+'<input style="width:100%;box-sizing:border-box" type="number" min="0" max="'+max+'" step="'+step+'" value="'+value+'" id="control-'+side+'-'+k+'">';
  group.querySelector('div').append(label);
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
const storeKey='catch08.control.1';
const fields=[...controlPanel.querySelectorAll('input'),...pitchSettingControls,...Object.keys(pitchCounts).map(s=>document.getElementById('pitch-'+s+'-preset'))];
function persistControls(){
 try{
  localStorage.setItem(storeKey,JSON.stringify(Object.fromEntries(fields.map(f=>[f.id,f.type==='checkbox'?f.checked:f.value]))));
  storageNote.textContent='이 브라우저에 저장했습니다.';
 }catch{storageNote.textContent='저장 불가 · 현재 창에서만 적용됩니다.'}
}
let restored={};
try{restored=JSON.parse(localStorage.getItem(storeKey)||'{}')||{}}catch{storageNote.textContent='현재 창에서만 적용됩니다.'}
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
function conditions(side,power){
 const index=2*++pitchCounts[side]-(side==='partner'?1:0);
 const s=settings(side),p=pitchConditions(sessionSeed^(side==='player'?0x6273:0),index,true,false,s);
 const c=Object.fromEntries(controlFields.map(([k,,def,max])=>{
  const input=controlId(side,k);
  return [k,input.value===''?def:T.MathUtils.clamp(input.valueAsNumber,0,max)];
 }));
 const widths=ThrowAuto.widths(80,p.rpm);
 const noise=k=>HumanPitch.triangular(HumanPitch.random(String(sessionSeed),index,k));
 const error=(key,u=noise(key))=>(2-c.gain)*c[key]*T.MathUtils.clamp(u,-1,1);
 const signed=x=>T.MathUtils.euclideanModulo(x+180,360)-180;
 const nominal={speed:s.speed*power,rpm:s.rpm,axis:s.axis,gyro:s.gyro,phase:s.phase};
 const edited=side==='player'&&gripEditor.edited();
 const phaseDelta=edited&&!controlId(side,'edit').checked?0:
  error('phase',signed(p.phase+noise('phase')*widths.phaseDeg-s.phase)/180);
 p.speed=T.MathUtils.clamp(nominal.speed+error('speed',(p.speed*power-nominal.speed)/5),1,s.speed);
 p.rpm=T.MathUtils.clamp(s.rpm+error('rpm',(p.rpm-s.rpm)/165),0,5500);
 p.axis=signed(s.axis+error('axis',signed(p.axis+noise('axis')*widths.axisDeg-s.axis)/16));
 p.gyro=T.MathUtils.clamp(s.gyro+error('gyro',(p.gyro+noise('gyro')*widths.gyroDeg-s.gyro)/13),-90,90);
 p.phase=T.MathUtils.euclideanModulo(s.phase+phaseDelta,360);
 if(edited){nominal.phase=null;p.phase=0} // Actual quaternion uses the saved hand-local orientation.
 const handCm=['x','y','z'].map(k=>error(k));
 p.control={index,gain:c.gain,nominal,sampled:{speed:p.speed,rpm:p.rpm,axis:p.axis,gyro:p.gyro,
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
