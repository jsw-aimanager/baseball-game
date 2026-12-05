(function(){
 const box=document.createElement('div');
 box.style.cssText='position:fixed;right:16px;bottom:16px;background:#183830;color:#fff6df;padding:12px;width:300px;border:1px solid #b68b56;border-radius:6px;z-index:20;font:13px system-ui';
 box.innerHTML='<label><input id="scanEnabled" type="checkbox"> OLB3 가시 실밥 검사</label><div id="scanBody" hidden><canvas id="scanCanvas" width="540" height="540" style="width:270px;height:270px;cursor:default"></canvas><label>좌우 회전 <input id="scanYaw" type="range" min="-180" max="180" value="0"></label><label>상하 회전 <input id="scanPitch" type="range" min="-90" max="90" value="0"></label><label><input id="scanFollow" type="checkbox" checked> 플레이 공의 회전과 동기화</label><p>사진에서 확인한 붉은 봉제 배치만 표시합니다. 높이·구멍·공력은 미검증입니다. 밝은 바탕과 점의 굵기는 검사 표시입니다.</p><small>YCB 055_baseball · Calli 외 · CC BY 4.0<br>OLB3 사진/스캔에서 추출·구면 정규화<br><a href="https://ycb-benchmarks.s3.amazonaws.com/index.html" style="color:#f3d49c">원본·라이선스</a></small></div>';
 document.body.appendChild(box);box.addEventListener('keydown',e=>{if(e.code!=='Escape')e.stopPropagation()});
 const enable=box.querySelector('#scanEnabled'),body=box.querySelector('#scanBody'),c=box.querySelector('canvas'),ctx=c.getContext('2d');
 const yaw=box.querySelector('#scanYaw'),pitch=box.querySelector('#scanPitch'),follow=box.querySelector('#scanFollow');
 let previous='',lastMs=0,lastPaint=-Infinity;
 enable.onchange=()=>{body.hidden=!enable.checked;previous=''};
 for(const e of [yaw,pitch,follow])e.oninput=()=>previous='';
 const points=OLB3.points;
 function render(){
  requestAnimationFrame(render);if(!enable.checked||performance.now()-lastPaint<33)return;lastPaint=performance.now();
  const t=clock(),p=active?.p||{rpm:0,axis:0,gyro:0,phase:0,preset:'two'};
  const q=follow.checked?BallPhysics.orientation(p,Math.max(0,(t-releaseAt)/1000)):[0,0,0,1];
  const key=JSON.stringify([q,yaw.value,pitch.value]);if(key===previous)return;previous=key;
  const start=performance.now(),a=Number(yaw.value)*Math.PI/180,b=Number(pitch.value)*Math.PI/180;
  const ca=Math.cos(a),sa=Math.sin(a),cb=Math.cos(b),sb=Math.sin(b);
  ctx.fillStyle='#152b26';ctx.fillRect(0,0,540,540);
  const grad=ctx.createRadialGradient(210,180,10,270,270,235);
  grad.addColorStop(0,'#fffdf0');grad.addColorStop(.7,'#e2ddcc');grad.addColorStop(1,'#89988d');
  ctx.fillStyle=grad;ctx.beginPath();ctx.arc(270,270,230,0,2*Math.PI);ctx.fill();
  ctx.fillStyle='#ad382d';ctx.beginPath();
  for(const point of points){
   let [x,y,z]=BallPhysics.rotate(q,point);
   const tx=ca*x+sa*z,tz=-sa*x+ca*z,ty=cb*y-sb*tz;z=sb*y+cb*tz;
   if(z>-.006)continue;
   const size=1.30;ctx.rect(270+230*tx-size/2,270-230*ty-size/2,size,size)
  }
  ctx.fill();lastMs=performance.now()-start;
 }
 window.ScanPreview={points,canvas:c,context:ctx,get renderMs(){return lastMs}};
 requestAnimationFrame(render)
})();
