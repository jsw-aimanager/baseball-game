import {approach} from './approach.js'
import {floorAt} from './surface.mjs'
import * as T from '../game/v05-release/vendor/three.module.js'
import {build,profile,sites} from './world.js'
import {game,dt} from './walk.js'
import {players} from './roam.js'
import {studio,finish} from './studio.js'
const el=id=>document.getElementById(id)
const scene=new T.Scene(),camera=new T.PerspectiveCamera(68,1,.035,430)
scene.background=new T.Color(profile.sky);scene.fog=new T.FogExp2(0xc6def1,.005)
let renderer=new T.WebGLRenderer({antialias:true})
let canvas=renderer.domElement;document.body.append(canvas)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFShadowMap
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1
const sky=new T.HemisphereLight(0xfffbf5,0xb4bcce,1.8)
const sun=new T.DirectionalLight(0xffedd0,2.05)
sun.position.fromArray(profile.sun);sun.castShadow=true
Object.assign(sun.shadow.camera,{left:-82,right:82,top:82,bottom:-82,near:.1,far:205})
sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.038
scene.add(camera,sun,sky)
const world=build(scene)
const dome=finish(T,scene,studio(T),sites)
renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
const {p,step,pickup,distance}=game(sites,world.solids)
function resize(){
 if(!renderer)return
 renderer.setPixelRatio(Math.min(devicePixelRatio,Number(el("pixels").value)));renderer.setSize(innerWidth,innerHeight)
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
}
el('pixels').onchange=()=>{resize();render()}
resize();addEventListener('resize',resize)
function oval(parent,color,x,y,z,a,b,c){
 const mesh=new T.Mesh(new T.SphereGeometry(1,16,12),new T.MeshStandardMaterial({color}))
 mesh.scale.set(a,b,c);mesh.position.set(x,y,z);parent.add(mesh);return mesh
}
for(const site of sites)world.solids.push({x:site.x,y:.9,z:site.z-site.len-.19,a:.28,b:.9,c:.28,npc:true})
el('welcome').textContent='운동장 준비 중'
const keyHand='campus.character.throwHand.v1'
let left=false
try{left=localStorage.getItem(keyHand)==='L'}catch{el('storage').textContent='이 브라우저에서는 저장할 수 없습니다'}
const pose=await players(T,scene,sites,world.layers)
const label=()=>left?'좌투 · 오른손 미트':'우투 · 왼손 미트'
function selectHand(next){
 if(active||loading||session||!p.held||p.ball?.loose)return
 left=next
 try{localStorage.setItem(keyHand,left?'L':'R')}catch{el('storage').textContent='현재 탭에서만 유지됩니다'}
 render()
}
el('rh').onclick=()=>selectHand(false)
el('lh').onclick=()=>selectHand(true)
function showProfile(){
 el('profile').hidden=!!(session||loading||active||!p.held||p.ball?.loose)
 el('lh').setAttribute('aria-pressed',String(left))
 el('rh').setAttribute('aria-pressed',String(!left))
}
const baseball=oval(scene,0xfffaed,0,0,0,.0366,.0366,.0366)

import {seam} from './seam.js'
seam(T,baseball)
let active=false,drag=false,acc=0,last=0,sensitivity=.002
let lockX,lockY
const keys=new Set()
let session=null,loading=false,current=null
const bar=document.createElement('aside')
bar.style.cssText='position:fixed;right:8px;bottom:5px;z-index:99;background:#102337ee;font:13px system-ui;color:#dcffaf;padding:6px 10px;pointer-events:none'
bar.hidden=true;document.body.append(bar)
const gate=document.createElement('dialog')
gate.innerHTML='<small></small><h2 aria-live="polite"></h2><progress></progress><p>준비되면 설정을 확인하고 시작을 눌러 주세요.</p><button id="again">다시 시도</button> <button id="exitGate">캠퍼스로 돌아가기</button>'
document.body.append(gate)
let ticket,role='catch',origin,warm,lastSetupView=0
function zone(){
 const options=sites.map(s=>{
  const dx=Math.abs(p.x-s.x),along=s.z-p.z
  const valid=s.kind==='catch'?dx<=23&&along>=-18&&along<=36:
    dx<=2.36&&along>=-2.5&&along<=s.len+1.8
  return {s,valid,d:Math.hypot(dx,Math.max(0,-along,along-s.len))}
 }).sort((a,b)=>a.d-b.d)
 return options.find(o=>o.valid)||options[0]
}
function inform(message){p.msg=message;p.ttl=3}
gate.style.cssText='position:fixed;top:auto;bottom:12%;margin:0 auto;max-width:88%;padding:8px 15px;border:0;border-radius:10px;background:#0a2036de;color:white;font:14px system-ui;z-index:110'
gate.querySelector('h2').style.cssText='display:inline;margin:0 8px;font-size:14px'
gate.querySelector('progress').remove()
gate.querySelector('p').style.margin='3px'
el('exitGate').textContent='취소 · C'
const cancel=()=>{
 if(!loading)return
 ticket?.abort();ticket=null;loading=false;warm=null;if(document.pointerLockElement)document.exitPointerLock()
 gate.close();restore();reset();render()
}
gate.oncancel=e=>{e.preventDefault();cancel()}
el('exitGate').onclick=cancel
el('again').onclick=()=>{cancel();enter()}
async function enter(){
 if(loading||session)return
 const {s:site,valid,d}=zone()
 if(!p.held){if(!active)resume();inform('공을 먼저 회수하세요 · E / Q');return}
 if(!valid){if(!active)resume();inform(site.name+' 쪽으로 이동 · 약 '+Math.ceil(d)+'m');return}
 if(!active){pose.unlock();resume();canvas.requestPointerLock?.()?.catch(()=>{})}
 origin={x:p.x,z:p.z,yaw:p.yaw,tilt:p.tilt}
 warm=site.kind
 const job=ticket=new AbortController(),signal=job.signal
 loading=true;current=site;keys.clear();p.ttl=0
 el('welcome').hidden=true
 gate.querySelector('small').textContent=site.name+'  /  '+label()
 el('again').hidden=false
 
 gate.querySelector('p').textContent='시점 이동 가능 · C 취소'
 el('again').hidden=true
 gate.show()
 const slow=setTimeout(()=>{
   if(ticket!==job)return
   gate.querySelector('p').textContent='장비 준비 중 · C 취소'
 },8000)
 async function progress(message){
   signal.throwIfAborted()
   gate.querySelector('h2').textContent=message
   await new Promise(resolve=>requestAnimationFrame(()=>setTimeout(resolve,0)))
   signal.throwIfAborted()
 }
 try{
   await progress('훈련 준비')
   const {load}=await import('./runtime.js')
   signal.throwIfAborted()
   const next=await load(site,world.solids.filter(s=>!s.npc),left,world.layers,signal,progress,detach,role)
   if(ticket!==job){next.close();return}
   session=next;loading=false;ticket=null;gate.close()
   canvas.remove();el('freeze')?.remove();active=false;keys.clear()
   p.held=false;bar.hidden=!!site.nativeRoom
   showProfile()
 }catch(e){
   if(ticket!==job)return
   console.error(e);restore();reset();render();if(document.pointerLockElement)document.exitPointerLock()
   gate.querySelector('h2').textContent='훈련을 준비하지 못했습니다'
   gate.querySelector('p').textContent=e.message
   el('again').hidden=false
 }finally{clearTimeout(slow)}
}

function leave(){
 const s=session.info()
 if(s.menu!=='home'&&!s.owner&&s.phase!=='rest'){
   bar.hidden=false;bar.textContent='공이 멈추거나 포구한 뒤 종료하세요';return
 }
 if(s.phase==='rest'&&!s.owner&&s.pos){
   const dir=current.kind==='pitch'?-1:1
   const pos=[current.x+dir*s.pos[0],s.pos[1],current.z-(dir<0?current.len:0)+dir*s.pos[2]]
   p.ball={state:{p:pos},loose:true,dead:true,out:pos[1]>2.1||Math.abs(pos[0]+41)>106||pos[2]<-81||pos[2]>65}
 }else p.held=true
 document.exitPointerLock()
 const old=session;session=null;bar.hidden=true;delete bar.dataset.info
 pose.settings(old.host.shadowRoot||old.host)
 try{old.close()}finally{restore()}
 p.ready=false;reset()
 // Restore the entry location and view.
 Object.assign(p,origin)
 el('welcome').insertAdjacentHTML('beforeend','<br>훈련 시작 지점 복귀 · '+current.name)
 render()
}
addEventListener('keydown',e=>{
 if(loading&&['Escape','KeyC'].includes(e.code)){cancel();return}
 if(e.code==='KeyF'&&!session&&!e.repeat){
   e.preventDefault();e.stopImmediatePropagation()
   if(loading){if(!el('again').hidden&&gate.querySelector('h2').textContent.includes('못했습니다'))el('again').click();return}
   enter();return
 }
 if(session&&e.code==='KeyF'&&!e.repeat){
   e.preventDefault();e.stopImmediatePropagation();leave()
 }
},true)
function reset(){
 showProfile()
 keys.clear();drag=false;p.reach=0;active=false;acc=0
 el('welcome').hidden=false
 el('welcome').innerHTML='<strong>클릭해서 '+(last?'계속하기':'운동장 입장')+'</strong>축구장 → 야외 3레인 → 오른쪽 출입문<br>Space 달리기　[ ] 감도　Esc 내 선수 설정'
}
function resume(){active=true;showProfile();el('welcome').hidden=true;last=performance.now()}
reset()
function detach(){
 if(!renderer)return
 active=false;pose.sleep()
 origin={x:p.x,z:p.z,yaw:p.yaw,tilt:p.tilt}
 renderer.render(scene,camera)
 const frozen=document.createElement('canvas')
 frozen.width=canvas.width;frozen.height=canvas.height
 frozen.getContext('2d').drawImage(canvas,0,0)
 frozen.style.cssText='position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:2'
 frozen.id='freeze';document.body.append(frozen)
 renderer.dispose();renderer.forceContextLoss()
 canvas.style.opacity='0';renderer=null
 sun.shadow.map?.dispose();sun.shadow.map=null
}
function restore(){
 if(renderer)return
 renderer=new T.WebGLRenderer({antialias:true})
 canvas.remove();el('freeze')?.remove();const next=renderer.domElement
 next.oncontextmenu=canvas.oncontextmenu;next.onmousedown=canvas.onmousedown
 canvas=next;document.body.insertBefore(canvas,bar)
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap
 renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1
 resize()
}
canvas.oncontextmenu=e=>e.preventDefault()
canvas.onmousedown=async e=>{
 if(loading||session)return
 if(!active){
   pose.unlock()
   lockX=e.clientX;lockY=e.clientY
   try{await canvas.requestPointerLock()}catch{resume()}
   if(!canvas.requestPointerLock)resume()
   return
 }
 if(e.button===2)drag=true

}
document.onpointerlockchange=()=>session||loading?null:document.pointerLockElement?resume():reset()
document.onpointerlockerror=()=>{if(!session&&!loading)resume()}
addEventListener('blur',()=>{if(session||loading)return;if(document.pointerLockElement)document.exitPointerLock();reset()})
addEventListener('mouseup',e=>{
 if(e.button===2)drag=false

})
addEventListener('mousemove',e=>{
 if(active&&(document.pointerLockElement||drag)){
   // Some locked browsers report the cursor warp to (0,0) on each click.
   if(document.pointerLockElement&&e.movementX===-lockX&&e.movementY===-lockY)return
   p.yaw-=e.movementX*sensitivity
   p.tilt=T.MathUtils.clamp(p.tilt-e.movementY*sensitivity,-1.3,1.3)
 }
})
addEventListener('keydown',e=>{
 if(!active||e.repeat)return
 keys.add(e.code)
 switch(e.code){
   case 'Escape':reset();if(document.pointerLockElement)document.exitPointerLock();break
   case 'KeyR':if(!loading)role=role==='catch'?'pitch':'catch';break
   case 'KeyE':case 'KeyQ':pickup();break
   case 'KeyB':if(p.ball?.out){p.ball=null;p.held=true}break
   case 'ShiftLeft':case 'ShiftRight':if(p.site)p.reach=.48;break
   case 'BracketLeft':sensitivity=Math.max(.0005,sensitivity-.00025);break
   case 'BracketRight':sensitivity=Math.min(.006,sensitivity+.00025);break
 }
})
addEventListener('keyup',e=>keys.delete(e.code))
function render(){
 const height=Math.max(floorAt(world.layers,p.x,p.z)[5],...sites.filter(s=>s.kind==='pitch').map(s=>Math.max(.1016,Math.min(.254,.254-(s.z-p.z-.1524)/12))*Math.max(0,Math.min(1,(2.7432-Math.hypot(s.x-p.x,s.z-p.z-.4572))/1.2192))))
 p.surface=height
 camera.position.set(p.x,p.eye+height,p.z);camera.rotation.set(p.tilt,p.yaw,0,'YXZ')
 showProfile();pose(p,baseball,left)
 baseball.visible=p.held||!!p.ball
 if(p.ball)baseball.position.fromArray(p.ball.state.p)
 dome.position.copy(camera.position)
 canvas.dataset.pose=[p.x,p.eye,p.z,p.yaw,p.tilt].map(n=>n.toFixed(3)).join(',')
 const point=zone(),nearby=point.valid?point.s:null
 if(active&&!loading){
  const target=point.d<11?point.s.kind:point.d>17?null:warm
  if(target!==warm){warm=target;approach(target)}
 }
 const area=p.x<-39?'야구장':p.z<-39?'훈련센터':p.z<-7?'야외 불펜':'축구장'
 el('zone').textContent=p.site?.name||area+'  /  자유 이동'
 el('score').textContent=(p.held?'공 보유':'공 회수 필요')+' · '+label()
 let hint=nearby?'F  '+nearby.name+' 시작':p.z>-9?'트랙 너머 중앙 흙길로 이동':p.z>-39?'흰 발판에서 F  ·  그물 오른쪽 길로 훈련동 진입':'실내 흙길에서 F'
 if(p.ball?.loose){
   const [x,y,z]=p.ball.state.p
   const a=Math.atan2(x-p.x,p.z-z)+p.yaw
   const arrow='↑↗→↘↓↙←↖'[(Math.round(a*4/Math.PI)%8+8)%8]
   hint=p.ball.out?'장외 · B 예비공':arrow+' 공 '+Math.hypot(x-p.x,z-p.z).toFixed(1)+' m  ·  근처에서 E / Q 회수'
 }else if(p.ttl>0&&!p.site)hint=p.msg
 if(nearby&&p.held&&p.ttl<=0)hint=nearby.kind==='pitch'?'F  '+nearby.name+' · '+(role==='pitch'?'투수':'포수')+'  /  R 역할 변경':'F  캐치볼 시작'
 el('hint').textContent=hint
 renderer.render(scene,camera)
}
function frame(now){
 if(session){
   try{session.tick(now)}catch(e){
     console.error(e)
     const old=session;session=null;bar.hidden=true;delete bar.dataset.info
     try{old.close()}finally{restore()}
     p.held=true;reset();render()
     el('welcome').textContent='훈련 실행 오류 · 클릭 후 F로 다시 시도'
     requestAnimationFrame(frame);return
   }
   const s=location.hash==='#qa'?session.info():session.status()
   if(current.nativeRoom&&(s.owner||s.phase==="rest"))bar.hidden=true
   bar.textContent=label()+'  /  '+current.name+(!s.owner&&s.phase!=='rest'?'  ·  공 진행 중':'  ·  F 캠퍼스 복귀')
   if(location.hash==='#qa')bar.dataset.info=JSON.stringify(s)
 }else if(active){
   acc+=Math.min(.12,Math.max(0,(now-last)/1000))
   while(acc>=dt){if(!loading)step(keys);acc-=dt}
   p.ready=loading
   if(!loading||now-lastSetupView>90){render();lastSetupView=now}
 }
 last=now;requestAnimationFrame(frame)
}
render();requestAnimationFrame(frame)


