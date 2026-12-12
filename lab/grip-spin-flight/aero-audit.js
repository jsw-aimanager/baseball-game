function seamAudit(o){
 // Hold p, v, and world omega fixed. Change either height or the ball frame, not both.
 const withHeight=h=>integrate({...o,air:{...o.air,seamOn:true,seamExperiment:true,seamHeightMm:h}});
 const reference=withHeight(0);
 const high=withHeight(.8890),low=withHeight(.6604), selected=withHeight(o.opts.airHeight);
 const sideways=V(...o.axis).cross(Math.abs(o.axis[1])<.8?V(0,1,0):V(1,0,0)).normalize();
 const rotated=new Quaternion().setFromAxisAngle(sideways,Math.PI/3).multiply(new Quaternion(...o.state.q));
 const layout=integrate({...o,state:{...o.state,q:rotated.toArray()},air:{...o.air,seamOn:true}});
 const sphere=integrate({...o,air:{...o.air,seamOn:true,useOLB3:false,seamExperiment:false,
   seam:o.air.seam*o.air.seamHeightMm/.7874}});
 const compare=(a,b)=>{
  if(a.event!=='plane'||b.event!=='plane')return null;
  return a.end.p.slice(0,2).map((x,k)=>1000*(x-b.end.p[k]))
 };
 const seamOff=integrate(o,true);
 const h0Exact=JSON.stringify(reference.arr)===JSON.stringify(seamOff.arr);
 return {h0Exact,low:compare(low,reference),high:compare(high,reference),selected:compare(selected,reference),layout:compare(layout,selected),shape:compare(sphere,selected),input:o};
}
let lastSeamAudit=null;
$('auditSeam').onclick=()=>{
 const box=$('seamAudit');try{
  const a=seamAudit(readOpts());lastSeamAudit=a;
  const f=(xs)=>xs?('좌우 '+xs[0].toFixed(2)+' mm · 높이 '+xs[1].toFixed(2)+' mm'):'두 공이 같은 비교면까지 도달하지 않음';
  const rows=[
   '기준: 0 mm. 실밥력 끔과 '+(a.h0Exact?'모든 비행 상태 일치':'불일치'),
   '0.6604 mm: '+f(a.low),
   '0.8890 mm: '+f(a.high),
   '같은 높이·같은 회전축, 실밥 배치만 60° 변경: '+f(a.layout),
   '같은 높이·같은 자세, 이상화 실밥 표본 − OLB3: '+f(a.shape),
   '모델 내부 대조. 연구에서 쓴 높이 두 값을 비교하되 공·방향·조건이 달라 실측과 일대일 비교하지 않음.'
  ];
  box.replaceChildren(...rows.map(s=>Object.assign(document.createElement('div'),{textContent:s})));
 }catch(e){box.textContent=e.message}
};
