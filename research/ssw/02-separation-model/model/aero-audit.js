function seamAudit(o){
 // Hold p, v, and world omega fixed. Change either height or the ball frame, not both.
 const step=.0005;
 const withHeight=h=>integrate({...o,air:{...o.air,seamOn:true,seamExperiment:true,seamHeightMm:h}},false,step);
 const reference=withHeight(0);
 const high=withHeight(.8890),low=withHeight(.6604), selected=withHeight(o.opts.airHeight);
 const sideways=V(...o.axis).cross(Math.abs(o.axis[1])<.8?V(0,1,0):V(1,0,0)).normalize();
 const rotated=new Quaternion().setFromAxisAngle(sideways,Math.PI/3).multiply(new Quaternion(...o.state.q));
 const layout=integrate({...o,state:{...o.state,q:rotated.toArray()},air:{...o.air,seamOn:true}},false,step);
 const sphere=integrate({...o,air:{...o.air,seamOn:true,useOLB3:false,seamExperiment:false,
   seam:o.air.seam*o.air.seamHeightMm/.7874}},false,step);
 const compare=(a,b)=>{
  if(a.event!=='plane'||b.event!=='plane')return null;
  return a.end.p.slice(0,2).map((x,k)=>1000*(x-b.end.p[k]))
 };
 const seamOff=integrate(o,true,step);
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

function compareGripLayouts(o){
 // The preset contributes only its rigid orientation. Do not run the contact solver again.
 const qFor=name=>{const a=presets[name];return new Quaternion().setFromEuler(new Euler(a.pitch*RAD,a.yaw*RAD,a.roll*RAD,'YXZ')).toArray()};
 // Keep playback at 2 ms; the small-delta comparison needs the independently checked 0.5 ms step.
 const stepS=.0005;
 const base=integrate(o,true,stepS);
 const run=q=>integrate({...o,state:{...o.state,q},air:{...o.air,seamOn:true}},false,stepS);
 const four=run(qFor('four')),two=run(qFor('two'));
 const rotating=P.length(o.w)>1e-8;
 const phaseQ=rotating?new Quaternion().setFromAxisAngle(V(...P.unit(o.w)),15*RAD).multiply(new Quaternion(...o.state.q)).toArray():null;
 const phase=phaseQ?run(phaseQ):null,unchanged=phase?run(o.state.q):null;
 const row=f=>f?.event==='plane'&&base.event==='plane'?{end:f.end.p[0]*1000,seam:(f.end.p[0]-base.end.p[0])*1000}:null;
 return {stepS,four:row(four),two:row(two),baseline:row(base),phaseMm:phase?.event==='plane'&&unchanged?.event==='plane'?(phase.end.p[0]-unchanged.end.p[0])*1000:null,
  inputs:[four,two,phase].filter(Boolean).map(f=>({p:f.input.state.p,v:f.input.state.v,w:f.input.w,q:f.input.state.q,air:f.input.air})),velocity:P.length(o.state.v)*3.6,rpm:P.length(o.w)*30/Math.PI,distance:o.opts.launchTgt};
}
$('compareGrips').onclick=()=>{
 const box=$('gripCompare');try{
  const a=compareGripLayouts(readOpts());
  const sign=x=>(x>=0?'+':'')+x.toFixed(2);
  const row=(r,n)=>r?n+' · 비교면 좌우 위치 '+sign(r.end)+' mm · 실밥 OFF 대비 '+sign(r.seam)+' mm (크기 '+Math.abs(r.seam).toFixed(2)+' mm)':n+' · 비교면 도달하지 않음';
  const rows=[
   `같은 발사점·발사벡터·월드 회전축·공기 조건: ${a.velocity.toFixed(1)} km/h · ${a.rpm.toFixed(0)} RPM · ${a.distance.toFixed(1)} m · +는 던지는 쪽 기준 오른쪽`,
   row(a.four,'포심 그립 자세'),row(a.two,'투심 그립 자세'),row(a.baseline,'실밥 OFF'),
   a.four&&a.two?'포심 − 투심 '+sign(a.four.end-a.two.end)+' mm · 방향이 반대여도 편향 크기는 따로 읽어야 해.':'',
   a.phaseMm===null?'위상 15°: 무회전 또는 비교면 미도달':'현재 자세의 위상만 +15°: '+(a.phaseMm>=0?'+':'')+a.phaseMm.toFixed(3)+' mm',
   '비행 근사식 결과 (계산 간격 0.5 ms). 고정한 릴리스에서 공의 자세만 바꿨으며 실제 투심·포심 투구의 spin 효율 차이는 포함하지 않아.'
  ];
  box.replaceChildren(...rows.filter(Boolean).map(s=>Object.assign(document.createElement('div'),{textContent:s})));
 }catch(e){box.textContent=e.message}
};
window.compareGripLayouts=compareGripLayouts;
let sswSnapshot=null;
function markSeamControl(){
 const legacy=$('sswMode').value==='legacy';
 $('airSeam').disabled=!legacy;
 $('airSeam').title=legacy?'':'기존 횡력 모델에만 적용돼.';
}
$('sswMode').addEventListener('input',markSeamControl);
markSeamControl();
$('sswInspect').onclick=()=>{
 const box=$('sswDescription');
 try{
  const o=readOpts(),v=P.add(o.state.v,P.scale(o.air.wind,-1));
  const sepa=P.separation(v,o.state.q,o.air,true);
  const detail=sepa.rows.map(r=>r.thetaDeg);
  const f=sepa.force.map(x=>x.toFixed(3));
  const end={};
  for(const model of ['legacy','separation','off']){
   const t=integrate({...o,air:{...o.air,seamOn:model!=='off',sswMode:model==='off'?'legacy':model}},model==='off',.0005);
   end[model]={event:t.event,p:t.end.p,t:t.end.t,v:t.end.v};
  }
  sswSnapshot={model:'sector-pressure-v1',dtS:.0005,initial:o.state,launchTgtM:o.opts.launchTgt,air:o.air,omega:o.w,separation:sepa,ends:end,
    pairedDeltaMm:Object.fromEntries(['legacy','separation'].map(k=>[k,end[k].event==='plane'&&end.off.event==='plane'?end[k].p.slice(0,2).map((x,i)=>1000*(x-end.off.p[i])):null]))};
  const endpoint=k=>{const d=sswSnapshot.pairedDeltaMm[k];return d?d.map(a=>a.toFixed(2)).join(' / ')+' mm':(end[k].event==='ground'?'지면 먼저 · '+(-end[k].p[2]).toFixed(2)+' m':'같은 비교면에 도달하지 않음')};
  const lines=['Re '+Math.round(sepa.re).toLocaleString()+' · '+'박리각 '+(detail.length?Math.min(...detail).toFixed(1)+'° ~ '+Math.max(...detail).toFixed(1)+'°':'실밥 효과 없음'),
    '릴리스 순간 실밥 압력차 힘 (X / Y / Z): '+f.join(' / ')+' N',
    '실밥 OFF 대비 좌우 / 상하 · 기존 '+endpoint('legacy')+' · 박리 '+endpoint('separation'),
    '0.5 ms 비교. 같은 릴리스로 계산. 박리·압력은 실측 보정 전 근사이며 CFD가 아니야.'];
  box.replaceChildren(...lines.map(s=>Object.assign(document.createElement('div'),{textContent:s})));
  if(sepa.rows.length){
   const ns='http://www.w3.org/2000/svg', svg=document.createElementNS(ns,'svg');
   svg.setAttribute('viewBox','0 0 330 101'); svg.setAttribute('role','img');
   svg.setAttribute('aria-label','공 둘레 위치별 박리각 비교');
   svg.style.cssText='display:block;width:min(100%,410px);background:#122129;margin-top:8px';
   const svgAdd=(tag,attrs,txt)=>{const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(txt)e.textContent=txt;svg.append(e);};
   for(const y of [70,100,140]){
    const at=88-(y-70);svgAdd('line',{x1:27,x2:323,y1:at,y2:at,stroke:'#455661'});
    svgAdd('text',{x:1,y:at+3,fill:'#bcc8cc','font-size':8},y+'°');
   }
   for(const [field,stroke] of [['baselineDeg','#a5b0bc'],['thetaDeg','#70dcc6']]){
    const all=[...sepa.rows,{...sepa.rows[0],deg:360}];
    svgAdd('polyline',{points:all.map(r=>[27+r.deg*296/360,88-(r[field]-70)].join(',')).join(' '),fill:'none',stroke,'stroke-width':2});
   }
   svgAdd('text',{x:28,y:12,fill:'#abc7ca','font-size':10},'공 둘레 0–360° · 회색: 실밥 없음 / 민트: 실밥 포함');
   box.append(svg);
  }
  $('sswExport').disabled=false;
 }catch(e){box.textContent=e.message;sswSnapshot=null;$('sswExport').disabled=true;}
};
$('sswExport').onclick=()=>{
 if(!sswSnapshot)return;
 const url=URL.createObjectURL(new Blob([JSON.stringify(sswSnapshot,null,2)],{type:'application/json'}));
 const a=document.createElement('a');a.href=url;a.download='ssw-separation-comparison.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
