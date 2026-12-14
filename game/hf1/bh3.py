from pathlib import Path
import hashlib
src=Path('shipped083/release/0.8.3/캐치볼-0.8.3.html')
s=src.read_bytes().decode()
assert hashlib.sha256(s.encode()).hexdigest()=='d09c4d894b486f9c28ab6afda0a8aef63fd39042e7a4e5954dc19c1d62d85c89'
l=s.splitlines()
def rep(a,b,n=1):
 global s
 assert s.count(a)==n,(a[:50],s.count(a))
 s=s.replace(a,b)
rep('0.8.3 RC2','0.8.3 HF1',2)
rep('partnerEffort=.82',"""partnerEffort=1;
const aimDefault=(side,k)=>side==='partner'?({upCm:20,radiusCm:15}[k]??0):0""")
rep('현재 82%','현재 100%',2)
rep(l[2276],"""controlPanel.innerHTML='<summary><span>제구 설정 · 나와 파트너</span> · ±최대 편차</summary><p>개발용 잠정값입니다. 게인 1은 표시 폭 그대로, 2는 오차 없음, 0은 두 배입니다. 구속 편차는 세기별 평균 중심의 삼각분포입니다. 1~180 km/h를 넘지 않도록 양쪽 폭을 함께 줄입니다. 평균이 180이면 편차가 없습니다. 같은 시드로 훈련을 다시 시작하면 같은 순서로 뽑습니다.</p><p>기록판은 릴리스 순간 공기의 흐름을 반영합니다. 회전축은 상대풍에 수직인 평면에서 던지는 사람의 오른쪽이 0°, 위가 +90°입니다. 회전효율은 전체 회전 중 상대풍에 수직인 회전의 비율입니다. 무회전 또는 축 방향이 정해지지 않으면 —로 표시합니다.</p><p>실밥 위상은 출발할 때의 공 방향입니다. 회전축 방향은 송구 기준 좌우·상하 평면에서 축이 도는 각도이고 자이로 기울기는 축이 그 평면을 벗어나는 각도입니다. 손 XYZ는 몸 기준 목표이며 실제 위치는 보이는 손이 결정합니다.</p>';""")
rep('  aimBox.append(el);',"""  el.querySelector('input').defaultValue=String(aimDefault(side,key));
  aimBox.append(el);""")
rep("input.value='0';persistControls()","input.value=input.defaultValue;persistControls()")
rep("조준 반경과 발사각 편차는 기본 0입니다.","파트너 조준 기본은 위 20 cm, 반경 15 cm입니다. 내 조준과 양측 발사각 편차는 기본 0입니다.")
rep(l[2319],"const storeKey='catch08.control.3';")
rep(l[2329],""" const fresh=localStorage.getItem(storeKey);
 const prior=fresh===null?localStorage.getItem('catch08.control.2'):null;
 const current=fresh??prior;
 if(prior)migrationNote.textContent='이전 설정의 0도 직접 입력한 값일 수 있어 그대로 사용합니다. 새 조준 기본값은 파트너 제구에서 복원할 수 있습니다. 상대 세기는 이제 100%입니다.';""")
rep(l[2378],""" const speedUnit=HumanPitch.triangular(HumanPitch.random(String(sessionSeed),index,'speed:'+side));""")
rep(l[2387],""" const speedWidth=Math.max(0,Math.min((2-c.gain)*c.speed,nominal.speed-1,releaseSpeedLimit-nominal.speed));
 const requestedSpeed=nominal.speed+speedWidth*speedUnit;""")
rep("power,requestedSpeed,speedLimited:requestedSpeed","power,speedUnit,speedWidth,requestedSpeed,speedLimited:speedWidth<(2-c.gain)*c.speed||requestedSpeed")
rep(l[7],l[7].replace('</div>','<span>회전축</span><span>회전효율</span></div>'))
rep('<span data-pitch-spin>—</span>','<span data-pitch-spin>—</span><span data-pitch-axis>—</span><span data-pitch-eff>—</span>',2)
rep(l[17],l[17]+'<small>축</small><span id="release-axis"></span><small>효율</small><span id="release-eff"></span>')
rep(l[2201],l[2201][:-2]+""", axis:row.querySelector('[data-pitch-axis]'),eff:row.querySelector('[data-pitch-eff]') }""")
rep(l[2212],l[2212].replace('speed, spin','speed, spin, axis, eff'))
rep(l[2214],"    spin.textContent=axis.textContent=eff.textContent='—';")
rep(l[2218],"""// Release only. Use the same relative flow as the lab. The basis faces the receiver for either thrower.
function readSpin(v,w,wind=[0,0,0]){
 const u=v.map((x,i)=>x-wind[i]),speed=Math.hypot(...u),omega=Math.hypot(...w);
 const missing={axis:'—',eff:'—'};
 if(!(omega>1e-8&&speed>1e-8))return missing;
 const f=u.map(n=>n/speed),cross=BallPhysics.cross;
 const active=Math.hypot(...cross(w,f))/omega;
 const eff=(Math.min(1,active)*100).toFixed(1)+'%';
 const r=cross(f,[0,1,0]),length=Math.hypot(...r);
 if(length<1e-8||active<1e-8)return {axis:'—',eff};
 const right=r.map(x=>x/length),up=cross(right,f);
 const angle=Math.atan2(BallPhysics.dot(w,up),BallPhysics.dot(w,right))*180/Math.PI;
 const rounded=Number(angle.toFixed(1));
 return {axis:(rounded>0?'+':'')+rounded.toFixed(1)+'°',eff};
}
function showReleaseReadout({side,v,w,params}) {""")
rep(l[2223],"""  const values=readSpin(v,w,params?.wind);
  entry.axis.textContent=document.getElementById('release-axis').textContent=values.axis;
  entry.eff.textContent=document.getElementById('release-eff').textContent=values.eff;
"""+l[2223])
rep(l[3095],l[3095]+"""
#scorebug{width:min(316px,49vw)}
#pitch-readouts .pitch-head,#pitch-readouts .pitch-row{grid-template-columns:1.17fr 1fr .85fr 1.25fr 1.25fr;gap:3px;padding:5px 7px;white-space:nowrap}
#release-callout{flex-wrap:wrap;align-items:baseline}
@media(max-width:605px){#scorebug{max-width:75vw;width:270px}#pitch-readouts .pitch-head,#pitch-readouts .pitch-row{font-size:9px;padding:4px 3px}#release-callout{font-size:9px;gap:2px}}
""")
# Preserve integration order, fixed ticks and outstanding time.
rep('function readHop(r){stats083.calls++;','let hopComputed=false;function readHop(r){stats083.calls++;')
rep(l[2532],' hopComputed=true;'+l[2532])
rep('while(accumulator+.00000001>=.002&&n++<250){step(.002);accumulator-=.002}',"""const deadline=performance.now()+10;
 while(accumulator+.00000001>=.002&&n++<250){
  hopComputed=false;step(.002);accumulator-=.002;
  if((hopComputed||n%4===0)&&performance.now()>=deadline)break;
 }""")
# Reuse one kernel scratch array per evaluation. No sector or sample decimation.
rep('const kernelSpan=sectors/9;', 'const kernelSpan=sectors/9,weights=new Float64Array(24);',3)
rep('hi=Math.floor(x+kernelSpan), weights=[];', 'hi=Math.floor(x+kernelSpan);',3)
rep('weights.push(f);sum+=f;', 'weights[j-lo]=f;sum+=f;',3)
rep('shed[i]+=amount*bell(angle,base[i]-7*rad,13*rad)*smooth(-4*rad,9*rad,base[i]-angle);','if(base[i]-angle > -4*rad)shed[i]+=amount*bell(angle,base[i]-7*rad,13*rad)*smooth(-4*rad,9*rad,base[i]-angle);',2)
# Only earlier obstacles participate. Stable insertion into numeric arrays.
rep(l[249],""" const dirs=[], stride=samples.length, counts=new Uint32Array(sectors);
 const size=sectors*stride;
 if(!buffers||buffers.a.length<size)buffers={a:new Float64Array(size),m:new Float64Array(size)};
 const {a:angles,m:masses}=buffers;""")
rep(l[239]+'\n'+l[240]+'\n'+l[241]+'\n'+l[242]+'\n'+l[243]+'\n'+l[244]+'\n'+l[245]+'\n'+l[246]+'\n'+l[247]+'\n'+l[248]+'\n const dirs=[], stride', 'let buffers;\n'+'\n'.join(l[239:249])+'\n const dirs=[], stride')
rep(l[282],"""   if(amount>0&&angle>=76*rad&&angle<base[i]+22*rad){
    const start=i*stride;let j=start+counts[i]++;
    while(j>start&&angles[j-1]>angle){angles[j]=angles[j-1];masses[j]=masses[j-1];j--}
    angles[j]=angle;masses[j]=amount;
   }""")
rep(l[290]+'\n'+l[291],"""  let survival=1,a=0,b1=0,meanTheta=0;
  for(let j=i*stride,end=j+counts[i];j<end;j++){
   const angle=angles[j],amount=masses[j];""")
rep('<script>// Sphere/plane contact.', '<script id="sphere-hf">// Sphere/plane contact.')
rep('let hopComputed=false;',r"""// Speculate on the independent free-flight prefixes only. Never use stale state,
// never wait for a worker and never cache a fractional final/defender-dependent step.
const hopPool=(()=>{
 const cache=new Map(), workers=[];
 let id=0,lead;
 function operate(){
  const P=BallPhysics;
  let gen,params;
  function advance(x,h,live){
   const state=P.flightStep(x,h,{...params,ground:false,angularVelocity:x.w});
   state.w=state.w||x.w;
   if(live&&(state.p[1]>8-P.R||Math.abs(state.p[0])>11.8||state.p[2]<-31.8||state.p[2]>15.8))return null;
   if(state.p[1]<=P.R){
    state.p[1]=P.R;
    const c=state.v[1]<-.8?SphereContact.hit(state.v,state.w,[0,1,0],.48,.32):SphereContact.roll(state.v,state.w,h);
    state.v=c.v;state.w=c.w;
   }
   return state;
  }
  self.onmessage=({data:d})=>{
   if(d.kind==='run'){
    gen=d.id;params=d.params;let x=d.x;
    for(let i=1;i<=900;i++){
     x=advance(x,.002,true);if(!x)break;
     if(i%4)continue;
     const z=x.p[2]-d.z,v=-x.v[2];
     if(v<1||z<-.6)break;
     if(z<=v*.42+1)postMessage({id:gen,i,x,count:Math.min(35,Math.ceil((z+.45)/(.014*v))+2)});
    }
   }else if(d.kind==='init'){gen=d.id;params=d.params}
   else if(d.id===gen){
    let y=d.x;const chain=[];
    for(let i=0;i<d.count;i++){y=advance(y,.014,false);chain.push(y)}
    postMessage({id:gen,i:d.i,x:d.x,chain});
   }
  }
 }
 function setup(){
  if(lead||navigator.hardwareConcurrency<4)return;
  const url=URL.createObjectURL(new Blob([BallPhysics.workerSource,'\n',document.getElementById('sphere-hf').textContent.replace('window.SphereContact','self.SphereContact'),'\n(',operate.toString(),')()'],{type:'text/javascript'}));
  try{
   let cursor=0;
   for(let j=0;j<Math.min(5,navigator.hardwareConcurrency-2);j++){
    const w=new Worker(url);workers.push(w);
    w.onmessage=({data})=>{if(data.id===id)cache.set(data.i,data)};
   }
   lead=new Worker(url);
   lead.onmessage=({data})=>{if(data.id===id)workers[cursor++%workers.length].postMessage(data)};
  }catch{lead=null}finally{URL.revokeObjectURL(url)}
 }
 function begin(side){
  id++;cache.clear();stats083.hits=0;
  if(side!=='player'||!lead||ball.params.sswMode==='legacy')return;
  const params=ball.params;
  for(const w of workers)w.postMessage({kind:'init',id,params});
  lead.postMessage({kind:'run',id,params,z:partner.root.position.z,x:{p:arr(ball.p),v:arr(ball.v),w:ball.w,q:ball.q,t:sim/1000,distance:0}});
 }
 function lookup(){
  const item=cache.get(ticks-ball.releaseTick);
  if(!item)return null;
  const x=item.x;
  if(!ball.p.equals(V(x.p))||!ball.v.equals(V(x.v))||!x.q.every((q,i)=>q===ball.q[i])||!x.w.every((w,i)=>w===ball.w[i]))return null;
  return item.chain;
 }
 return {setup,begin,lookup}
})();
let hopComputed=false;""")
rep(l[2814],l[2814]+'hopPool.begin(side);')
rep("function start(){gripEditor.reset();resetRun();for(const a of Object.values(actors))","function start(){if(!['A','B'].includes(aeroModelSelect.value))hopPool.setup();gripEditor.reset();resetRun();for(const a of Object.values(actors))")
rep(' let time=0,depth=z;',' let time=0,depth=z,chain=hopPool.lookup();')
rep(l[2538],"""  if(dt===.014&&chain?.[i]){
   const next=chain[i];state={...next};spin=next.w;delete state.w;stats083.hits++;stats083.steps++;
   time+=dt;depth=V(state.p).sub(r.root.position).dot(forward);continue;
  }
  chain=null;
"""+l[2538])
for name in ['game','release/0.8.3']:
 f=Path('hot',name,src.name);f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(s.encode())
print(len(s.encode()),hashlib.sha256(s.encode()).hexdigest())