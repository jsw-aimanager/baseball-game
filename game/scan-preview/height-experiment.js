(function(){
const panel=document.createElement('details');panel.style.cssText='position:fixed;left:16px;bottom:16px;width:390px;max-width:90vw;background:#183830;color:#fff6df;padding:12px;z-index:25;font:13px system-ui';
panel.innerHTML='<summary>돌출·공력 가설 실험</summary><p>NASA MLB 이상화 단면 참고 · OLB3 실측 아님</p><label>실 높이 <select id="heightChoice"><option value="0">0 mm</option><option value="0.7874" selected>NASA 대표 0.7874 mm</option></select></label><canvas id="heightPlot" width="700" height="250" style="width:350px;height:125px;cursor:default"></canvas><p>가죽 볼록함 0.4572 mm · 홈 깊이 0.2794 mm<br>가로 폭과 곡선은 개념도이며 실측 단면 좌표가 아닙니다.</p><label><input id="heightForce" type="checkbox"> 별도 경험식 민감도 비교</label><p>실밥 힘만 h / 0.7874 mm 배율로 비교하는 미보정 가설입니다. 실제 힘·항력의 높이 법칙으로 사용할 수 없습니다. 기본 게임에는 적용되지 않습니다.</p><button id="heightRun">같은 릴리스로 계산</button><pre id="heightResult" style="white-space:pre-wrap">선택 후 계산하세요.</pre><a style="color:#efd6a3" href="https://ntrs.nasa.gov/citations/20230006483">NASA Pomeroy 2023, slide 15</a>';
document.body.appendChild(panel);
panel.addEventListener('keydown',e=>{if(e.code!=='Escape')e.stopPropagation()});
const select=panel.querySelector('select'),plot=panel.querySelector('canvas'),ctx=plot.getContext('2d'),toggle=panel.querySelector('input'),button=panel.querySelector('button'),out=panel.querySelector('pre');
function draw(){
 const h=Number(select.value),enabled=h>0;ctx.fillStyle='#142c26';ctx.fillRect(0,0,700,250);
 const series=[['실 돌출',h,'#d16a50'],['가죽 볼록함',enabled?.4572:0,'#dbc09b'],['홈',enabled?-.2794:0,'#93aea1']];
 for(let i=0;i<3;i++){
  const [name,height,color]=series[i],start=20+i*230;
  ctx.strokeStyle='#70887d';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(start,155);ctx.lineTo(start+205,155);ctx.stroke();
  ctx.strokeStyle=color;ctx.lineWidth=4;ctx.beginPath();
  for(let j=0;j<=100;j++){const x=j/100,y=155-height*115*Math.sin(Math.PI*x)**2;ctx[j?'lineTo':'moveTo'](start+205*x,y)}
  ctx.stroke();ctx.fillStyle='#f7e7cc';ctx.font='19px sans-serif';ctx.fillText(name+' '+height.toFixed(4)+' mm',start,230)
 }
}
select.onchange=draw;draw();
const source=BallPhysics.workerSource.replace('pressure*p.seam*4','pressure*p.seam*4*(p.heightFactor===undefined?1:p.heightFactor)');
const calculation=`onmessage=e=>{
 const p={speed:100,rpm:60,axis:35,gyro:0,phase:45,rx:0,ry:1.8,extension:1.3,tx:0,ty:1.2,drag:.35,seam:.08,seamOn:true,preset:'two',heightFactor:e.data.enabled?e.data.mm/.7874:0};
 const run=(factor,dt,on=true)=>BallPhysics.simulate({...p,heightFactor:factor,seamOn:on},[0,.06],dt,true);
 const zero=run(0,.001),selected=run(p.heightFactor,.001),fine=run(p.heightFactor,.0005),off=run(0,.001,false),nominal=run(1,.001);
 postMessage({heightMm:e.data.mm,enabled:e.data.enabled,factor:p.heightFactor,
 deltaCm:selected.end.p.map((n,i)=>(n-zero.end.p[i])*100),
 nominalDeltaCm:nominal.end.p.map((n,i)=>(n-zero.end.p[i])*100),
 integrationErrorM:Math.hypot(...fine.end.p.map((n,i)=>n-selected.end.p[i])),
 zeroVsOffM:Math.hypot(...off.end.p.map((n,i)=>n-zero.end.p[i])),
 repeat:JSON.stringify(selected.end)===JSON.stringify(run(p.heightFactor,.001).end)})
}`;
const worker=new Worker(URL.createObjectURL(new Blob([source,calculation],{type:'text/javascript'})));
worker.onmessage=e=>{
 window.HeightExperiment.last=e.data;button.disabled=false;
 const r=e.data;out.textContent='선택 높이 '+r.heightMm+' mm / 실험 배율 '+r.factor.toFixed(2)+'\n0높이 대비 Δx,y,z (cm)\n'+r.deltaCm.map(n=>n.toFixed(4)).join(', ')+'\nNASA대표 ON-OFF (cm)\n'+r.nominalDeltaCm.map(n=>n.toFixed(4)).join(', ')+'\n적분간격 차이 '+r.integrationErrorM.toExponential(2)+' m\n0높이 vs 실밥OFF '+r.zeroVsOffM.toExponential(2)+' m';
};
worker.onerror=()=>{out.textContent='실험 계산 실패';button.disabled=false};
button.onclick=()=>{button.disabled=true;out.textContent='계산 중…';worker.postMessage({mm:Number(select.value),enabled:toggle.checked})};
window.HeightExperiment={last:null,source,plot};
})();
