const eyeDepth=.78;
const canvas=document.querySelector('canvas'),scene=canvas.getContext('2d',{alpha:false}),button=document.querySelector('button'),diag=document.querySelector('aside');
let g=scene;
const gloveLayer=document.getElementById('gloveLayer'),front=gloveLayer.getContext('2d');
const queue=[],worker=new Worker(URL.createObjectURL(new Blob([BallPhysics.workerSource,model.textContent,
  'onmessage=e=>{const start=performance.now(), f=prepare(e.data.params||pitchConditions(e.data.session,e.data.index));postMessage({...f,returning:!!e.data.params,ms:performance.now()-start},[f.xyz.buffer])}'],{type:'text/javascript'})));
const sessionSeed=crypto.getRandomValues(new Uint32Array(1))[0];
let pitchIndex=0,running=false,active=null,releaseAt=0,clickAt=null,result='',nextAt=0,hits=0,total=0;
let hand={x:0,y:1.48},history=[],w,h,focal,lastCost=0;
function resize(){w=innerWidth;h=innerHeight;focal=h/(2*Math.tan(Number(fov.value)*Math.PI/360));const d=Math.min(devicePixelRatio,1.5);canvas.width=w*d;canvas.height=h*d;scene.setTransform(d,0,0,d,0,0);gloveLayer.width=canvas.width;gloveLayer.height=canvas.height;front.setTransform(d,0,0,d,0,0)}
onresize=resize;resize();fov.oninput=()=>{document.querySelector("output").value=fov.value+"°";resize()};
function schedule(){worker.postMessage({session:sessionSeed,index:pitchIndex++})}
worker.onmessage=e=>{if(e.data.returning){outgoing=e.data;stage="throw";releaseAt=performance.now();msg.textContent="파트너에게 송구";return}queue.push(e.data);if(!running&&queue.length===3){button.disabled=false;button.textContent='연습 시작'}};
worker.onerror=()=>{msg.textContent='물리 준비 실패 · 브라우저를 새로고침하세요'};
for(let i=0;i<3;i++)schedule();
function next(now){if(!queue.length){msg.textContent='다음 공 계산 중';return}stage='receive';released=false;contactEvent=null;motion.splice(0,motion.length-1);caught=null;rushed=false;outgoing=null;active=queue.shift();schedule();releaseAt=Math.max(now+1150,lastAiRelease+5000);clickAt=null;result='';history=[pose(now)];msg.textContent='WASD 이동 · 마우스 글러브 · 클릭 포구'}
button.onclick=()=>{button.hidden=true;running=true;next(performance.now())};
let stage='idle',body=0,bodyZ=0,lastAiRelease=-Infinity,released=false,contactEvent=null,caught=null,rushed=false,outgoing=null,handReady=0;
let returnAim=null,tries=0,returns=0;
const keys=new Set(),motion=[{t:0,x:0,z:0,vx:0,vz:0}];
function feet(t){
 let i=motion.length-1;while(i>0&&motion[i].t>t)i--;
 const m=motion[i],dt=Math.max(0,(t-m.t)/1000);
 return {x:Math.max(-1.2,Math.min(1.2,m.x+m.vx*dt)),z:Math.max(-.25,Math.min(1.7,m.z+m.vz*dt))};
}
function recordMotion(t){
 const f=feet(t),dx=Number(keys.has('KeyD'))-Number(keys.has('KeyA')),dz=Number(keys.has('KeyW'))-Number(keys.has('KeyS'));
 const scale=1.55/(Math.hypot(dx,dz)||1);
 motion.push({...f,t,vx:dx*scale,vz:dz*scale})
}
function crossing(now){
 if(!released||now<releaseAt)return null;
 const end=Math.min((now-releaseAt)/1000,active.end);
 const gap=t=>position(active,t)[2]-feet(releaseAt+1000*t).z;
 if(gap(end)>0)return null;
 let lo=0,hi=end;for(let i=0;i<32;i++){const mid=(lo+hi)/2;if(gap(mid)>0)lo=mid;else hi=mid}
 return {arrival:hi,contact:position(active,hi),p:active.p}
}
function pose(t){return {x:hand.x,y:hand.y,t}}
function move(e){hand={x:Math.max(-.95,Math.min(.95,(e.clientX-w/2)/(focal*(1/eyeDepth-.22)))),y:Math.max(.65,Math.min(2.35,(h*.47-e.clientY+focal*(1.65/eyeDepth-.22*1.53))/(focal*(1/eyeDepth-.22))))};if(stage==='receive')history.push(pose(e.timeStamp))}
canvas.onpointermove=move;
function sendBack(){stage='loading';msg.textContent='송구 준비';const base=pitchConditions(sessionSeed^0x6273,tries++);
 worker.postMessage({params:returnConditions(base,feet(performance.now()).x,returnAim,caught.grip,rushed,feet(performance.now()).z)})}
canvas.onpointerdown=e=>{
 if(!active||e.button!==0)return;
 move(e);
 if(stage==='receive'&&clickAt===null&&released)clickAt=(e.timeStamp-releaseAt)/1000;
 if(stage==='receive'){resolveContact(e.timeStamp);if(stage==='receive'){if(clickAt===null)clickAt=(e.timeStamp-releaseAt)/1000;return}}
 if(stage==='miss'&&caught?.zone==='miss'&&clickAt===null&&e.timeStamp<releaseAt+1000*(contactEvent.arrival+.15)){msg.textContent='늦었어요';return}
 if(stage==='transfer'||stage==='held'){
   if(returnAim)return;returnAim={...hand};
   rushed=stage==='transfer'&&e.timeStamp<handReady;
   if(rushed){handReady+=100;msg.textContent='빠른 연결 · 공 빼는 중'}
   else sendBack();
 }
};
function key(e,down){
 if(e.code==='Backquote'&&down){diag.hidden=!diag.hidden;return}
 if(!running||!['KeyW','KeyA','KeyS','KeyD'].includes(e.code))return;
 e.preventDefault();if(keys.has(e.code)===down)return;
 if(down)keys.add(e.code);else keys.delete(e.code);
 recordMotion(e.timeStamp)
}
onkeydown=e=>key(e,true);onkeyup=e=>key(e,false);
function stopFeet(){keys.clear();recordMotion(performance.now())}
onblur=stopFeet;document.addEventListener('visibilitychange',()=>{if(document.hidden)stopFeet()});
function handAt(t){let a=history[0];for(const b of history){if(b.t>t){const k=Math.max(0,(t-a.t)/(b.t-a.t));return {x:a.x+(b.x-a.x)*k,y:a.y+(b.y-a.y)*k}}a=b}return a}
function project(x,y,z){const k=focal/(z-bodyZ+eyeDepth);return [w/2-hand.x*focal*.22+(x-body)*k,h*.47+(hand.y-1.53)*focal*.22+(1.65-y)*k,k]}
function line(a,b,color,size){g.strokeStyle=color;g.lineWidth=size;g.lineCap='round';g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()}
function oval(x,y,rx,ry,color,angle=0){g.fillStyle=color;g.beginPath();g.ellipse(x,y,rx,ry,angle,0,Math.PI*2);g.fill()}
function field(){const horizon=project(0,1.65,30)[1];g.fillStyle='#b8d8d4';g.fillRect(0,0,w,horizon);g.fillStyle='#48765c';g.fillRect(0,horizon,w,h-horizon);
  for(let i=-22;i<=22;i++){const [x,y,k]=project(i*3,2.4,32);oval(x,y,2.3*k,(2+Math.cos(i*13)*.6)*k,'#587c70')}
  const fence=project(0,2.3,27),base=project(0,0,27);g.fillStyle='#28574f';g.fillRect(0,fence[1],w,base[1]-fence[1]);
  for(let i=-35;i<=35;i+=3){const x=project(i,0,27)[0];line([x,fence[1]],[x,base[1]],'#447069',2)}
  for(let z=1;z<27;z+=4){if(z+2<=bodyZ)continue;const a=project(0,0,Math.max(z,bodyZ)),b=project(0,0,z+2);g.fillStyle='#527d5f';g.fillRect(0,b[1],w,a[1]-b[1])}
  const [x,y,k]=project(0,0,17);oval(x,y,2.5*k,.24*k,'#b38b66');for(const s of [-1,1])line(project(s*2,0,Math.max(1,bodyZ)).slice(0,2),project(s*2,0,23).slice(0,2),'#c6c6a2',2);
}
function partner(t){const p=active?.p||{rx:-.28,ry:1.72,extension:1.25},z=18.44-p.extension,[x,y,k]=project(0,0,z);
  const pt=(a,b)=>[x+a*k,y-b*k],limb=(a,b,c,s)=>line(pt(...a),pt(...b),c,k*s);
  const lift=Math.max(0,Math.min(1,1+t/.7)),reach=Math.min(1,Math.max(0,1+t/.20)),follow=Math.min(1,Math.max(0,t/.25));
  const palm=[-.22-.28*lift+(.50+p.rx)*reach+.27*follow,1.03+.84*lift+(p.ry-1.87)*reach-.7*follow];
  for(const s of [-1,1]){limb([s*.10,.92],[s*.20,.12],'#e7dfc9',.16);limb([s*.20,.07],[s*.29,.06],'#253f3c',.12)}
  limb([0,.94],[0,1.43],'#d9ae6b',.40);limb([-.14,1.43],[-.42,1.22+.32*lift],'#d6a16f',.12);limb([-.42,1.22+.32*lift],palm,'#d6a16f',.095);
  const target=[.22,1.22];
  if(outgoing&&(stage==='throw'||stage==='finish')){
    const progress=stage==='finish'?1:Math.min(1,Math.max(0,(performance.now()-releaseAt)/1000/outgoing.arrival));
    const seen=position(outgoing,Math.min(outgoing.arrival,progress*outgoing.arrival));
    target[0]+=progress*Math.max(-.84,Math.min(.42,-seen[0]-.22));
    target[1]+=progress*Math.max(-.46,Math.min(.84,seen[1]-1.22));
  }
  limb([.16,1.40],target,'#d6a16f',.12);oval(...pt(...target),k*.13,k*.15,'#714a31');oval(...pt(0,1.69),k*.13,k*.16,'#d5a078');oval(...pt(-.02,1.81),k*.18,k*.075,'#24463f');
  if(t<0)oval(...pt(...palm),k*.037,k*.037,'#fff6dc');
}
let backend='Canvas 2D';
const sprite=document.getElementById('sprite');
const gpu=sprite.getContext('webgl',{alpha:true,antialias:false,powerPreference:'high-performance'});
const seam=Array.from({length:97},(_,i)=>BallPhysics.seamPoint(i*Math.PI/48));
function drawBall(pos,t,p,reverse=false){
 const center=[pos[0]-body,pos[1]-1.65,pos[2]-bodyZ+eyeDepth],opt=BallRenderer.optics(center,focal);
 if(!opt)return;
 const [x,y]=project(...pos),q=BallPhysics.orientation(p,t),view=reverse?v=>[-v[0],v[1],-v[2]]:v=>v;
 const extent=opt.centerDiameter*(opt.distance/center[2])**2;
 const tile=extent>155?320:extent>60?192:80;
 if(sprite.clientWidth!==tile){sprite.style.width=tile+'px';sprite.style.height=tile+'px'}
 const size=tile;
 if(gpu&&!gpu.isContextLost()&&extent<size*.85){
   const report=BallRenderer.draw(sprite,q,view,{center,focal});
   if(!report.error){backend=report.backend;sprite.style.transform='translate('+(x-size/2)+'px,'+(y-size/2)+'px)';sprite.style.visibility='visible';return}
 }
 backend='Canvas 2D';
 // Perspective silhouette of a sphere is an ellipse away from the optical axis.
 const [cx,cy,z]=center,R=BallPhysics.R,den=z*z-R*R;
 const sx=x+focal*cx*R*R/(z*den),sy=y-focal*cy*R*R/(z*den);
 const b=focal*R/Math.sqrt(den),a=b*Math.sqrt((opt.distance**2-R*R)/den);
 if(sx+a<0||sx-a>w||sy+a<0||sy-a>h)return;
 const light=g.createRadialGradient(sx-b*.28,sy-b*.30,b*.04,sx,sy,a);
 light.addColorStop(0,'#fffef1');light.addColorStop(.7,'#e8e1cf');light.addColorStop(1,'#939789');
 oval(sx,sy,a,b,light,Math.atan2(-cy,cx));
 if(b<2.5)return;
 g.beginPath();let pen=false;
 for(const v of seam){const n=view(BallPhysics.rotate(q,v));
 if(n[0]*cx+n[1]*cy+n[2]*z>=-R){pen=false;continue}
 const px=x+focal*((cx+n[0]*R)/(z+n[2]*R)-cx/z),py=y-focal*((cy+n[1]*R)/(z+n[2]*R)-cy/z);
 g[pen?'lineTo':'moveTo'](px,py);pen=true}
 g.strokeStyle='#a45f50';g.lineWidth=Math.max(.48,b*.045);g.stroke()
}
// The visible part of a sphere nearer than a leather panel is convex.
// Project its tangent contour and its circular intersection with the panel.
function frontCap(pos,plane){
 const c=[pos[0]-body,pos[1]-1.65,pos[2]-bodyZ+eyeDepth],R=BallPhysics.R;
 const axis=BallPhysics.unit(c),u=BallPhysics.unit(BallPhysics.cross(axis,[0,1,0])),v=BallPhysics.cross(axis,u);
 const d=Math.hypot(...c),inset=-R*R/d,ring=R*Math.sqrt(1-(R/d)**2);
 const dz=plane-pos[2],section=Math.sqrt(Math.max(0,R*R-dz*dz)),points=[];
 function point(dx,dy,dz){points.push(project(pos[0]+dx,pos[1]+dy,pos[2]+dz).slice(0,2))}
 for(let i=0;i<48;i++){const a=i*Math.PI/24,cs=Math.cos(a),sn=Math.sin(a);
   point(section*cs,section*sn,dz);
   const tangent=axis.map((n,j)=>inset*n+ring*(cs*u[j]+sn*v[j]));
   if(tangent[2]<=dz)point(...tangent);
 }
 points.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
 function half(list){const hull=[];for(const p of list){while(hull.length>=2){
 const b=hull[hull.length-1],a=hull[hull.length-2];
 if((b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]))break;hull.pop()}hull.push(p)}hull.pop();return hull}
 return half(points).concat(half(points.reverse()))
}
function glove(now,pos,right){
 const closed=stage==='transfer'||(clickAt!==null&&(now-releaseAt)/1000>=clickAt&&(now-releaseAt)/1000<clickAt+.22);
 // Each panel is projected at its own world depth. Draw it on the near or
 // far side of the ball, splitting the panel mask when the sphere straddles it.
 function panel(depth,hx,hy,paint){
   const z=bodyZ+depth,[x,y,k]=project(hx,hy,z);
   const draw=ctx=>{g=ctx;g.save();g.translate(x,y);g.scale(k*.19,k*.19);paint();g.restore()};
   if(!pos||pos[2]+BallPhysics.R<=z){draw(scene);return}
   if(pos[2]-BallPhysics.R>=z){draw(front);return}
   draw(scene);front.save();front.beginPath();front.rect(0,0,w,h);
   const cap=frontCap(pos,z);cap.forEach(([px,py],i)=>i?front.lineTo(px,py):front.moveTo(px,py));front.closePath();
   front.clip('evenodd');draw(front);front.restore()
 }
 const x=body+hand.x,y=hand.y;
 panel(.052,x,y,()=>{oval(-.20,.38,.83,.78,'#593b2d',-.36);oval(0,.06,.53,.49,'#71482f')});
 panel(-.040,x,y,()=>{for(let i=0;i<4;i++){let a=-.89+i*.38;oval(a,-.37-Math.sin(i*.9)*.22,.22,closed?.43:.68,'#955e3b',a*.24);line([a-.07,-.59],[a+.06,-.60],'#e2b581',.045)}
 oval(.62,.02,.27,.69,'#a97047',.43)});
 panel(-.080,x,y,()=>line([-.34,.96],[-.85,2.25],'#e0b089',.52));
 panel(-.155,x,y,()=>line([-.72,1.94],[-1.34,3.72],'#26463e',.59));
 if(right)panel(-.17,right[0],right[1],()=>oval(0,.26,.28,.49,'#d4a27b'));
 g=scene;
}
function compose(now,pos,t,p,reverse=false,right=null){
 sprite.style.visibility='hidden';front.clearRect(0,0,w,h);
 glove(now,pos,right);
 if(pos)drawBall(pos,t,p,reverse);
}
function resolveContact(now){
 if(stage!=='receive')return;
 const event=crossing(now);if(!event)return;contactEvent=event;
 const at=releaseAt+event.arrival*1000;
 const rel=handAt(at),foot=feet(at).x;
 caught=receive(event,clickAt,{x:rel.x+foot,y:rel.y,body:foot});
 total++;returnAim=null;
 caught.edgeSign=Math.sign(event.contact[0]-foot-rel.x)||1;
 if(caught.zone==='pocket'||caught.zone==='wrist'){
   hits++;stage='transfer';handReady=at+caught.transfer;
   caught.offset=[event.contact[0]-foot-rel.x,event.contact[1]-rel.y];
   msg.textContent=caught.label+' · '+(caught.fumble?'공을 더듬는 중':'자동으로 공 빼는 중')+' · 클릭하면 빠른 송구';
 }else{stage='miss';nextAt=at+1100;msg.textContent=caught.label}
 updateScore()
}
function updateScore(){score.textContent='포구 '+hits+' / '+total+'　리턴 '+returns+' / '+tries}
function frame(now){
 const start=performance.now();const here=feet(now);body=here.x;bodyZ=here.z;
 if(running&&(stage==='miss'||stage==='finish')&&now>=nextAt)next(now);
 if(stage==='receive'&&!released&&now>=releaseAt){released=true;releaseAt=now;lastAiRelease=now}
 resolveContact(now);
 if(stage==='transfer'&&now>=handReady){
   if(returnAim)sendBack();else{stage='held';msg.textContent='오른손 준비 · 파트너 쪽으로 마우스를 옮겨 클릭 송구'}
 }
 let t=(now-releaseAt)/1000,pos=null,params=active?.p,reverse=false;
 if(stage==='receive'&&t>=0||stage==='miss'&&t<=active.end){
   pos=position(active,t);
   if(caught?.zone==='edge'){const dt=Math.max(0,t-contactEvent.arrival);pos[0]+=caught.edgeSign*dt*1.8}
 }else if(stage==='throw'){
   reverse=true;params=outgoing.p;const local=position(outgoing,t);
   pos=[-local[0],local[1],17.19-local[2]];
   if(t>=outgoing.arrival&&aiReceives(outgoing)||t>=outgoing.end){
     const ok=aiReceives(outgoing);if(ok)returns++;
     msg.textContent=ok?'파트너 포구 · 다음 공':'폭투 · 파트너가 공을 놓쳤어요';
     stage='finish';nextAt=now+(ok?800:1450);updateScore()
   }
   if(t<.085)pos=null;
 }
 g=scene;field();partner(stage==='receive'?t:1);
 let right=null;
 if(['transfer','held','loading'].includes(stage)){
   const blend=stage==='transfer'?Math.max(0,Math.min(1,1-(handReady-now)/caught.transfer)):1;
   const left=[body+hand.x+caught.offset[0],hand.y+caught.offset[1]];
   const bx=left[0]*(1-blend)+(body+.28)*blend,by=left[1]*(1-blend)+1.46*blend;
   if(blend>.1)right=[bx,by];
   pos=[bx,by,bodyZ-.14*blend];t=contactEvent.arrival;params=active.p
 }
 compose(now,pos,t,params,reverse,right);
 if(!diag.hidden)diag.textContent=backend+' · draw '+lastCost.toFixed(2)+' ms / 8.33 · Worker '+(active?.ms||0).toFixed(0)+' ms · 대기 '+queue.length;
 lastCost=performance.now()-start;requestAnimationFrame(frame)
}
requestAnimationFrame(frame);
