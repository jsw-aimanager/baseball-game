const P=window.BallPhysics, axesOptions={
  launchSpeed:['초기 구속 (km/h)',100,10,180,1], launchRPM:['초기 회전 (RPM)',1800,0,5000,10],
  launchYaw:['던지는 좌우 각 (°)',0,-25,25,.1], launchPitch:['던지는 상하 각 (°)',5,-30,45,.1],
  launchAxis:['회전축 각 (°)',0,-180,180,1], launchGyro:['자이로 각 (°)',0,-90,90,1],
  launchX:['릴리스 좌우 (m)',0,-2,2,.01], launchY:['릴리스 높이 (m)',1.65,.08,3,.01],
  launchTgt:['비교면 거리 (m)',18,2,45,.1]
}, aeroOptions={
  airHeight:['실밥 높이 (mm)',.7874,0,1.4,.0001], airDrag:['항력 계수 Cd',.35,0,.7,.01], airSeam:['실밥 반응 계수',.08,0,.2,.001],
  airX:['횡풍 +X (m/s)',0,-15,15,.1], airY:['상향풍 +Y (m/s)',0,-15,15,.1], airZ:['역풍 +Z (m/s)',0,-15,15,.1]
};
function inputGroup(target,params){
  for(const [id,[label,value,min,max,step]] of Object.entries(params)){
    const l=document.createElement('label');l.textContent=label;
    const input=document.createElement('input');Object.assign(input,{id,type:'number',value,min,max,step});l.append(input);$(target).append(l)
  }
}
inputGroup('flightInputs',axesOptions);inputGroup('airInputs',aeroOptions);
function readOpts(){
 const opts={};
 for(const [id,[label,,min,max]] of Object.entries({...axesOptions,...aeroOptions})){
   const v=$(id).valueAsNumber;
   if(!Number.isFinite(v)||v<min||v>max)throw new Error(label+' 범위: '+min+' ~ '+max);
   opts[id]=v;
 }
 const yaw=opts.launchYaw*RAD, elevation=opts.launchPitch*RAD;
 const forward=V(Math.sin(yaw)*Math.cos(elevation),Math.sin(elevation),-Math.cos(yaw)*Math.cos(elevation));
 const right=forward.clone().cross(V(0,1,0)).normalize(), up=right.clone().cross(forward);
 const axis=opts.launchAxis*RAD, gyro=opts.launchGyro*RAD, ballFixed=$('axisFrame').value==='ball';
 const direction=ballFixed
  ?V(Math.cos(axis)*Math.cos(gyro),Math.sin(axis)*Math.cos(gyro),-Math.sin(gyro)).applyQuaternion(baseball.quaternion)
  :right.multiplyScalar(Math.cos(axis)*Math.cos(gyro)).addScaledVector(up,Math.sin(axis)*Math.cos(gyro)).addScaledVector(forward,Math.sin(gyro));
 direction.normalize();
 const q=baseball.quaternion.toArray();let w=direction.clone().multiplyScalar(opts.launchRPM*2*Math.PI/60).toArray();
 const state={t:0,p:[opts.launchX,opts.launchY,0],v:forward.multiplyScalar(opts.launchSpeed/3.6).toArray(),q,distance:0};
 let release=null;
 if($('contactMode').checked){
  release=applyRelease(state,w);state.v=release.v;w=release.w;
  if(release.rpm>1e-8)direction.fromArray(release.axis)
 }
 return {opts,state,w,axis:direction.toArray(),release,mode:ballFixed?'ball':'world',air:{angularVelocity:w,drag:opts.airDrag,seam:opts.airSeam,seamOn:$('useSeams').checked,wind:[opts.airX,opts.airY,opts.airZ],ground:false,useOLB3:true,seamExperiment:true,seamHeightMm:opts.airHeight,sswMode:$('sswMode').value}};
}
const gripArrow=new ArrowHelper(V(1,0,0),ctr,.085,0xeec080,.012,.005);scene.add(gripArrow);
function updateGripAxis(){
 try{const o=readOpts();gripArrow.setDirection(V(...o.axis));gripArrow.visible=P.length(o.w)>1e-9}catch{gripArrow.visible=false}
}
function writeGripQuaternion(q){
 const e=new Euler().setFromQuaternion(q,'YXZ');
 for(const [k,value] of [['pitch',e.x],['yaw',e.y],['roll',e.z]]){
  active[k]=Math.round(value/RAD*100000)/100000;
  $(k).value=active[k];$(k+'Val').value=Number(active[k].toFixed(1))+'°'
 }
 refresh();
}
$('dragBall').onclick=e=>{
 const b=e.currentTarget, next=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',String(next));b.textContent=next?'공 돌리기 켜짐':'공 돌리기';
};
$('phaseDial').onclick=()=>{
 try{const o=readOpts();if(o.mode==='ball'&&o.release)throw Error('공에 고정 + 손가락 힘 모드에서는 축도 바뀔 수 있어. 릴리스 고정 비교를 사용해.');writeGripQuaternion(baseball.quaternion.clone().premultiply(new Quaternion().setFromAxisAngle(V(...o.axis),15*RAD)))}catch(e){statusFlight(e.message)}
};

// Pointer on the ball rotates the seam orientation; empty space orbits the camera.
function ballScreenPosition(){
 const q=baseball.position.clone().project(camera),b=renderer.domElement.getBoundingClientRect();
 return [b.left+(q.x+1)*b.width/2,b.top+(1-q.y)*b.height/2];
}
function overGripBall(e){
 const b=renderer.domElement.getBoundingClientRect(),ray=new Raycaster();
 if(!b.width||!b.height)return false;
 ray.setFromCamera(new Vector2((e.clientX-b.left)*2/b.width-1,1-(e.clientY-b.top)*2/b.height),camera);
 return ray.ray.intersectsSphere(new Sphere(baseball.position,R));
}
function updateGripPresetLabel(){
 for(const [id,key] of [['gripFour','four'],['gripTwo','two']])$(id).setAttribute('aria-pressed',String(preset===key));
 const d=fittedPresets[preset], details=contactFit.detail(), center=baseball.position.toArray();
 const edited=Object.keys(specs).some(k=>Math.abs(active[k]-d.controls[k])>.0001)||
   Object.keys(d.contactFitBends).some(k=>Math.abs((details[k]??0)-d.contactFitBends[k])>.0001)||
   center.some((x,i)=>Math.abs(x-d.ballCenterHandM[i])>1e-7);
 $('gripPresetLabel').textContent=gripNames[preset]+(edited?' · 조정됨':' · 기본 자세');
}
function wireGripPresets(){
 for(const [id,key] of [['gripFour','four'],['gripTwo','two'],['gripLoose','loose']]){
  $(id).onclick=()=>{preset=key;$('hand').checked=true;applyFactory(preset);sync();say(gripNames[preset]+' 적용')};
 }
}

const spinScene=new Scene(), spinCamera=new PerspectiveCamera(31,1,.01,5);
spinScene.background=new Color('#152a33');spinScene.add(new HemisphereLight('#ffecd3','#819fb6',2.2));
const lamp=new DirectionalLight('#fff4db',3.1);lamp.position.set(.3,.5,.25);spinScene.add(lamp);
const fill=new DirectionalLight('#a5d6ff',1.2);fill.position.set(-.2,.1,-.25);spinScene.add(fill);
const spinRenderer=new WebGLRenderer({antialias:true,alpha:false});spinRenderer.setPixelRatio(Math.min(devicePixelRatio,1.5));spinRenderer.outputColorSpace=SRGBColorSpace;
$('spinScene').append(spinRenderer.domElement);
const loader=new TextureLoader(),atlas=loader.load('RELIEF_URI',()=>{try{drawSpin()}catch{}}),hide=loader.load('HIDE_URI',()=>{try{drawSpin()}catch{}});
atlas.wrapS=hide.wrapS=hide.wrapT=RepeatWrapping;
const n=8;
/*__BALL_SURFACE__*/
const finishSurface=surface(), closeBall=new Mesh(new SphereGeometry(R,64,40),finishSurface.mat);
spinScene.add(closeBall);
const flightAxis=new ArrowHelper(V(1,0,0),V(),.055,0xeec080,.009,.004);
const phaseDot=new Mesh(new SphereGeometry(.0011,12,6),new MeshBasicMaterial({color:'#b4edcb'}));
const phaseLocal=V(...seam[0]).normalize().multiplyScalar(R+.00065);
spinScene.add(flightAxis,phaseDot);
spinCamera.position.set(.127,.077,.158);spinCamera.lookAt(0,0,0);
let current=null,pinned=null,control=null,realTime=0,shown=0,demo=false,playing=false,raf=0,stale=false;
const range=$('timeline'), btn=$('playFlight'), fmt=x=>Number(x).toFixed(3);
function statusFlight(s){$('flightStatus').textContent=s}
function drawSpin(){
 let o, q, w, axis;
 if(current&&!demo){o=current.input; q=atTime(current,shown).q;w=o.w;axis=o.axis}
 else {try{o=readOpts()}catch{return}q=P.advance(o.state.q,o.w,demo?shown:0);w=o.w;axis=o.axis}
 const u=finishSurface.uniforms;
 closeBall.quaternion.fromArray(q).normalize();
 flightAxis.setDirection(V(...axis));flightAxis.visible=P.length(w)>1e-9;
 phaseDot.position.copy(phaseLocal).applyQuaternion(closeBall.quaternion);
 const divisor=Number($('shutter').value);
 const span=divisor?Math.min(shown,1/divisor):0;
 u.pixels.value=spinRenderer.domElement.height*spinCamera.projectionMatrix.elements[5]*R/spinCamera.position.length();
 u.sweep.value=span*P.length(w);
 for(let i=0;i<n&&span;i++){
   const past=P.advance(o.state.q,w,shown-span*(i+.5)/n);
   u.turn.value[i].fromArray(past).invert().multiply(closeBall.quaternion);
 }
 spinRenderer.render(spinScene,spinCamera);
 const rel=o.state.v.map((v,i)=>v-o.air.wind[i]);
 const trans=o.w.some(Boolean)?P.length(P.cross(P.unit(o.w),P.unit(rel))):0;
 $('spinRead').textContent=(P.length(o.w)*30/Math.PI).toFixed(0)+' RPM · 초기 유효 회전 '+(P.length(o.w)*30/Math.PI*trans).toFixed(0)+' RPM';
}
function resizeSpin(){
 const c=$('spinScene'),w=Math.max(1,c.clientWidth),h=Math.max(1,c.clientHeight);
 spinRenderer.setSize(w,h);spinCamera.aspect=w/h;spinCamera.updateProjectionMatrix();drawSpin()
}
function updateSpinPreview(){try{releaseOutput(readOpts())}catch{}if(current&&!demo){stale=true;statusFlight('그립이나 초기조건이 바뀌었어. 다시 던지면 새 궤적이 나와.')}else drawSpin()}
function integrate(input,skipSeams=false,h=.002){
 const air={...input.air,seamOn:input.air.seamOn&&!skipSeams};
 let a=input.state; const arr=[a];
 const plane=-input.opts.launchTgt;
 const bisect=(origin,pred)=>{
   let l=0,r=h;for(let i=0;i<22;i++){const m=(l+r)*.5;if(pred(P.step(origin,m,air)))r=m;else l=m}
   return P.step(origin,r,air)
 };
 for(let i=0;i<Math.ceil(8/h);i++){
   let b=P.step(a,h,air),hits=[];
   if(![...b.p,...b.v,...b.q].every(Number.isFinite))throw Error('비행 계산값이 범위를 벗어났어.');
   if(b.p[1]<=P.R)hits.push([bisect(a,s=>s.p[1]<=P.R),'ground']);
   if(b.p[2]<=plane)hits.push([bisect(a,s=>s.p[2]<=plane),'plane']);
   if(hits.length){const [end,event]=hits.sort((x,y)=>x[0].t-y[0].t)[0];arr.push(end);return {arr,end,event,input,air}}
   arr.push(b);a=b;
 }
 return {arr,end:a,event:'limit',input,air};
}
function atTime(f,t){
 const arr=f.arr;t=Math.min(t,f.end.t);
 let low=0,high=arr.length-1;
 while(high-low>1){const mid=(high+low)>>1;if(arr[mid].t<=t)low=mid;else high=mid}
 return t===arr[high].t?arr[high]:P.step(arr[low],t-arr[low].t,f.air)
}
function drawPlot(canvas,index){
 const width=canvas.clientWidth||300,height=canvas.clientHeight||126,d=Math.min(devicePixelRatio,2);
 if(canvas.width!==Math.round(width*d)||canvas.height!==Math.round(height*d)){canvas.width=Math.round(width*d);canvas.height=Math.round(height*d)}
 const c=canvas.getContext('2d');c.setTransform(d,0,0,d,0,0);c.fillStyle='#122129';c.fillRect(0,0,width,height);
 const x0=42,x1=width-15,y0=17,y1=height-24;
 const curves=[[control,'#c1c9d1',[4,4]],[pinned,'#edc27e',[]],[current,'#b4edcb',[]]].filter(([f])=>f);
 const maxX=Math.max(2,...curves.map(([f])=>f.input.opts.launchTgt));
 let mn=index===1?0:-.06,mx=index===1?2:.06;
 for(const [f] of curves)for(const s of f.arr){mn=Math.min(mn,s.p[index]);mx=Math.max(mx,s.p[index])}
 if(index===0){const a=Math.max(Math.abs(mn),Math.abs(mx))*1.12;mn=-a;mx=a}else mx*=1.1;
 const xx=x=>x0+(x1-x0)*x/maxX, yy=y=>y1-(y1-y0)*(y-mn)/(mx-mn);
 c.font='10px system-ui';c.fillStyle='#a7b6bc';c.fillText(index===1?'높이 m':'좌우 m',6,12);
 c.strokeStyle='#314a54';c.lineWidth=1;c.setLineDash([]);
 for(let i=0;i<=4;i++){
  const x=maxX*i/4,v=mn+(mx-mn)*i/4;
  c.beginPath();c.moveTo(xx(x),y0);c.lineTo(xx(x),y1);c.moveTo(x0,yy(v));c.lineTo(x1,yy(v));c.stroke();
  c.fillText(x.toFixed(x%1===0?0:1),xx(x)-4,height-7);
  if(i===0||i===2||i===4)c.fillText(v.toFixed(index===0?2:1),4,yy(v)+3);
 }
 for(const [f,color,dash] of curves){
   c.strokeStyle=color;c.setLineDash(dash);c.lineWidth=1.6;c.beginPath();
   f.arr.forEach((s,i)=>{if(i%3&&i!==f.arr.length-1)return;const x=xx(-s.p[2]),y=yy(s.p[index]);if(i)c.lineTo(x,y);else c.moveTo(x,y)});
   c.stroke();
 }
 if(current){const s=atTime(current,demo?0:shown);c.setLineDash([]);c.fillStyle='#edf9f2';c.beginPath();c.arc(xx(-s.p[2]),yy(s.p[index]),3.2,0,Math.PI*2);c.fill()}
}
const eventName=e=>({plane:'비교면 통과',ground:'첫 지면 접촉',limit:'8초 한도'})[e];
function stats(){
 if(!current)return;
 const row=(f,name)=>name+' '+eventName(f.event)+' · '+fmt(f.end.t)+' s · '+(-f.end.p[2]).toFixed(2)+ ' m 전진 · 좌우 '+(f.end.p[0]*100).toFixed(1)+' cm · 높이 '+(f.end.p[1]*100).toFixed(1)+' cm';
 const diff=(other,label)=>{
  if(other.event!=='plane'||current.event!=='plane'||Math.abs(other.end.p[2]-current.end.p[2])>1e-6)return label+': 동일 비교면에 둘 다 도달하지 않아 차이를 표시하지 않음.';
  const d=current.end.p.map((x,i)=>(x-other.end.p[i])*100);
  return label+': 좌우 '+d[0].toFixed(2)+' cm · 높이 '+d[1].toFixed(2)+' cm';
 };
 $('flightStats').replaceChildren(...[row(current,'현재'),pinned&&row(pinned,'고정'),control&&diff(control,'실밥력 제외 대비'),pinned&&diff(pinned,'고정 투구 대비')].filter(Boolean).map(s=>Object.assign(document.createElement('div'),{textContent:s})));
}
/*__FIELD_VIEW__*/
function draw(){
 drawField();drawSpin();drawPlot($('sidePlot'),1);drawPlot($('topPlot'),0);
 $('stamp').value=fmt(shown)+' s';if(current&&!demo)range.value=shown;
}
function pause(){playing=false;btn.textContent='재생';cancelAnimationFrame(raf);raf=0}
function tick(now){
 if(!playing)return;
 const dt=Math.max(0,(now-realTime)/1000);realTime=now;
 shown+=dt*Number($('playSpeed').value);
 if(demo){if(shown>60)shown=0}
 else if(shown>=current.end.t){shown=current.end.t;pause()}
 draw();if(playing)raf=requestAnimationFrame(tick)
}
function start(){if(playing)return;playing=true;btn.disabled=false;btn.textContent='일시정지';realTime=performance.now();raf=requestAnimationFrame(tick)}
function launch(autoplay){
 try{
  const o=readOpts();releaseOutput(o);
  const next=integrate(o), without=$('useControl').checked&&o.air.seamOn?integrate(o,true):null;
  pause();current=next;control=without;stale=false;demo=false;shown=0;
  range.disabled=btn.disabled=$('pinFlight').disabled=$('exportFlight').disabled=false;
  range.max=current.end.t;range.value=0;statusFlight(eventName(current.event)+' · 초기조건 저장됨');stats();draw();if(autoplay)start();
 }catch(e){statusFlight(e.message)}
}
$('fire').onclick=()=>launch(true);
$('realField').onclick=()=>{
 $('playSpeed').value='1';
 if(current&&!stale){pause();demo=false;range.disabled=false;shown=0;draw();start()}
 else launch(true)
};
$('quickSpin').onclick=()=>{
 try{readOpts();pause();demo=true;shown=0;range.disabled=true;draw();start()}catch(e){statusFlight(e.message)}
};
btn.onclick=()=>{if(playing)pause();else if(demo||current){if(!demo&&shown>=current.end.t)shown=0;start()}};
range.oninput=()=>{pause();demo=false;shown=Number(range.value);draw()};
$('shutter').onchange=drawSpin;
$('pinFlight').onclick=()=>{if(!current)return;pinned=current;$('clearFlight').disabled=false;stats();draw();statusFlight('마지막으로 던진 투구를 고정했어.')};
$('clearFlight').onclick=()=>{pinned=null;$('clearFlight').disabled=true;stats();draw()};
for(const id of Object.keys({...axesOptions,...aeroOptions}).concat(['axisFrame','useSeams','useControl','sswMode'])){
 $(id).addEventListener('input',()=>{if(id==='useControl'&&current){control=$(id).checked&&current.air.seamOn?integrate(current.input,true):null;stats();draw();return}paint();updateSpinPreview()});
}
function csv(sets){
 const rows=['run,event,t_s,x_m,y_m,z_m,vx_mps,vy_mps,vz_mps,qx,qy,qz,qw,wx_rad_s,wy_rad_s,wz_rad_s,Fdrag_x_N,Fdrag_y_N,Fdrag_z_N,Fmagnus_x_N,Fmagnus_y_N,Fmagnus_z_N,Fseam_x_N,Fseam_y_N,Fseam_z_N,Fgravity_x_N,Fgravity_y_N,Fgravity_z_N,axis_frame,rpm,air_x_mps,air_y_mps,air_z_mps,Cd,seam_gain,seam_on,target_plane_dist_m,seam_height_mm,ssw_mode'];
 for(const [name,f] of sets)if(f) for(const s of f.arr){
  const F=P.forces(s.v,s.q,f.air), o=f.input;
  rows.push([name,s===f.end?f.event:'',s.t,...s.p,...s.v,...s.q,...o.w,...F.drag,...F.magnus,...F.seam,...F.gravity,o.mode,(P.length(o.w)*30/Math.PI),...f.air.wind,f.air.drag,f.air.seam,f.air.seamOn,o.opts.launchTgt,f.air.seamHeightMm,f.air.sswMode??'legacy'].join(','));
 }
 return rows.join('\n')+'\n';
}
$('exportFlight').onclick=()=>{
 const url=URL.createObjectURL(new Blob([csv([['current',current],['pinned',pinned],['no_seam',control]])],{type:'text/csv'}));
 const a=document.createElement('a');a.href=url;a.download='catchball-grip-flight.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
};
/*__RELEASE_UI__*/
/*__AERO_AUDIT__*/
/*__CFD__*/
function initializeFlight(){
 fieldView=makeFieldView();drawField();
 new ResizeObserver(resizeSpin).observe($('spinScene'));
 new ResizeObserver(()=>{drawPlot($('sidePlot'),1);drawPlot($('topPlot'),0)}).observe(document.querySelector('.plots'));
 resizeSpin();draw();
}
window.flightLab={initial:readOpts,report:()=>({current,pinned,control,shown,demo,stale,displayQ:closeBall.quaternion.toArray()}),run:integrate,csv,seamAudit:()=>lastSeamAudit,field:()=>fieldView?.read(),paintField:()=>fieldView?.force()};
