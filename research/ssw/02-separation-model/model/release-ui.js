const forceParams={
 pressIndex:['검지 수직력 (N)',35,0,100,1], shearIndex:['검지 전단력 (N)',15,-60,60,1],
 pressMiddle:['중지 수직력 (N)',35,0,100,1], shearMiddle:['중지 전단력 (N)',15,-60,60,1],
 impulseTime:['접촉 시간 (ms)',5,0,15,.1], impulseMu:['마찰계수',.55,0,1.5,.01]
};
inputGroup('contactInputs',forceParams);
function applyRelease(state,w){
 const vals={};for(const [id,[name,,min,max]] of Object.entries(forceParams)){
  const v=$(id).valueAsNumber;
  if(!Number.isFinite(v)||v<min||v>max)throw Error(name+' 범위: '+min+' ~ '+max);
  vals[id]=v
 }
 const fit=contactFit.read();
 const hasPenetration=!!fit?.totalPenetrating;
 const dir=({x:[1,0,0],y:[0,1,0],z:[0,0,1]})[$('fingerShearDir').value];
 const fingers=['Index','Middle'].map(id=>{
  const location=fit?.groups[id]?.pad;
  return {id,normal:location?P.unit(location.point.map((x,k)=>x-fit.center[k])):null,direction:dir,
   gapMm:hasPenetration?Math.min(fit.worst.mm,-.002):location?.mm,
   normalForce:vals['press'+id],tangentialForce:vals['shear'+id]}
 });
 const result=window.ReleaseContact.resolve({v:state.v,w,p:state.p,q:state.q,mass:P.MASS,radius:R,dt:vals.impulseTime/1000,mu:vals.impulseMu,contacts:fingers,minGapMm:-.001,maxGapMm:$('fingerGapModel').value==='rigid'?0:.75});
 return {...result,preV:state.v.slice(),preW:w.slice(),globalPenetration:hasPenetration};
}
function releaseOutput(o){
 const el=$('releaseResult');if(!o?.release){el.textContent='수동 초기조건 사용 중';return}
 const r=o.release;
 const labels={contact:'표면 접촉',proxy:'양의 간격 · 변형 근사',hover:'미접촉',unknown:'접점 없음',penetration:'관통으로 차단'};
 const list=r.contacts.map(c=>ko[c.id]+' '+labels[c.status]+(Number.isFinite(c.gapMm)?' · 간격 '+c.gapMm.toFixed(3)+' mm':'')+' · 적용 전단 '+c.appliedTangentialForce.toFixed(2)+' N');
 const axis=r.rpm>.01?' · 축 ('+r.axis.map(x=>x.toFixed(3)).join(', ')+')':' · 회전 없음';
 const detail=(P.length(r.preV)*3.6).toFixed(2)+' → '+(P.length(r.v)*3.6).toFixed(2)+' km/h · '+(P.length(r.preW)*30/Math.PI).toFixed(0)+' → '+r.rpm.toFixed(0)+' RPM'+axis;
 el.replaceChildren(...[detail,...list,...(r.globalPenetration?['손 메시가 공을 관통해 두 손가락의 힘을 차단함. 위에서 접촉을 맞춰줘.']:[])].map(s=>Object.assign(document.createElement('div'),{textContent:s})));
}
for(const id of [...Object.keys(forceParams),'contactMode','fingerShearDir','fingerGapModel']){
 $(id).addEventListener('input',()=>{try{releaseOutput(readOpts());paint();updateSpinPreview()}catch(e){$('releaseResult').textContent=e.message}});
}
