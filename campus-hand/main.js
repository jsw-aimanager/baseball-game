import * as T from '../game/v05-release/vendor/three.module.js'
import {build,profile,sites} from '../campus-v1/world.js'
import {game,dt} from '../campus-v1/play.js'
import {load,players} from './runtime.js'
const el=id=>document.getElementById(id)
const scene=new T.Scene(),camera=new T.PerspectiveCamera(68,1,.035,430)
scene.background=new T.Color(profile.sky);scene.fog=new T.FogExp2(0xc6def1,.005)
const renderer=new T.WebGLRenderer({antialias:true})
const canvas=renderer.domElement;document.body.append(canvas)
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFShadowMap
const sky=new T.HemisphereLight(0xfffbf5,0xb4bcce,1.8)
const sun=new T.DirectionalLight(0xffedd0,2.05)
sun.position.fromArray(profile.sun);sun.castShadow=true
Object.assign(sun.shadow.camera,{left:-82,right:82,top:82,bottom:-82,near:.1,far:205})
sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.038
scene.add(camera,sun,sky)
const world=build(scene)
const dome=new T.Mesh(new T.SphereGeometry(340,48,24),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 d; void main(){ d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 d;
 void main(){
 vec3 v=normalize(d);
 vec3 col=mix(vec3(.86,.94,1.),vec3(.17,.55,.93),pow(max(v.y,0.),.44));
 float sun=max(dot(v,normalize(vec3(-40.,66.,36.))),0.);
 gl_FragColor=vec4(col+vec3(1.,.94,.8)*(.2*pow(sun,14.)+pow(sun,950.)),1.);
 }`
}))
scene.add(dome)
renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
const {p,step,pickup,distance}=game(sites,world.solids)
function resize(){
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setSize(innerWidth,innerHeight)
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
}
resize();addEventListener('resize',resize)
function oval(parent,color,x,y,z,a,b,c){
 const mesh=new T.Mesh(new T.SphereGeometry(1,16,12),new T.MeshStandardMaterial({color}))
 mesh.scale.set(a,b,c);mesh.position.set(x,y,z);parent.add(mesh);return mesh
}
for(const site of sites)world.solids.push({x:site.x,y:.9,z:site.z-site.len-.19,a:.28,b:.9,c:.28,npc:true})
el('welcome').textContent='선수와 장비 준비 중 · Q'
const keyHand='campus.character.throwHand.v1'
let left=false
try{left=localStorage.getItem(keyHand)==='L'}catch{el('storage').textContent='이 브라우저에서는 저장할 수 없습니다'}
const pose=await players(T,scene,sites)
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
const seam=new T.Mesh(new T.TorusGeometry(.83,.025,5,32),new T.MeshBasicMaterial({color:0xa12428}))
seam.position.z=.55;baseball.add(seam)
let active=false,drag=false,acc=0,last=0,sensitivity=.002
let lockX,lockY
const keys=new Set()
let session=null,loading=false,current=null
const bar=document.createElement('aside')
bar.style.cssText='position:fixed;right:8px;bottom:5px;z-index:99;background:#102337ee;font:13px system-ui;color:#dcffaf;padding:6px 10px;pointer-events:none'
bar.hidden=true;document.body.append(bar)
async function enter(){
 const site=sites.find(s=>distance(s)<1.8)
 if(!site||loading||session||!p.held)return
 loading=true;current=site;reset();document.exitPointerLock()
 el('welcome').textContent=site.name+' · 원본 불러오는 중…'
 try{
   session=await load(site,world.solids.filter(s=>!s.npc),left)
   p.held=false
   bar.hidden=false
   el('welcome').hidden=true
 }catch(e){console.error(e);el('welcome').textContent='훈련 준비 실패 · '+e.message+' · 클릭 후 F 재시도'}
 finally{loading=false;showProfile()}
}
function leave(){
 const s=session.info()
 if(!s.owner&&s.phase!=='rest'){
   bar.textContent='공이 멈추거나 포구한 뒤 종료하세요';return
 }
 if(s.phase==='rest'&&!s.owner&&s.pos){
   const dir=current.kind==='pitch'?-1:1
   const pos=[current.x+dir*s.pos[0],s.pos[1],current.z-(dir<0?current.len:0)+dir*s.pos[2]]
   p.ball={state:{p:pos},loose:true,dead:true,out:pos[1]>2.1||Math.abs(pos[0]+41)>106||pos[2]<-81||pos[2]>65}
 }else p.held=true
 document.exitPointerLock()
 const old=session;session=null;bar.hidden=true;delete bar.dataset.info
 old.close()
 reset();render()
}
addEventListener('keydown',e=>{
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
canvas.oncontextmenu=e=>e.preventDefault()
canvas.onmousedown=async e=>{
 if(loading||session)return
 if(!active){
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
   case 'KeyF':enter();break
   case 'KeyE':case 'KeyQ':pickup();break
   case 'KeyB':if(p.ball?.out){p.ball=null;p.held=true}break
   case 'ShiftLeft':case 'ShiftRight':if(p.site)p.reach=.48;break
   case 'BracketLeft':sensitivity=Math.max(.0005,sensitivity-.00025);break
   case 'BracketRight':sensitivity=Math.min(.006,sensitivity+.00025);break
 }
})
addEventListener('keyup',e=>keys.delete(e.code))
function render(){
 camera.position.set(p.x,p.eye,p.z);camera.rotation.set(p.tilt,p.yaw,0,'YXZ')
 showProfile();pose(p,baseball,left)
 baseball.visible=p.held||!!p.ball
 if(p.ball)baseball.position.fromArray(p.ball.state.p)
 dome.position.copy(camera.position)
 canvas.dataset.pose=[p.x,p.eye,p.z,p.yaw,p.tilt].map(n=>n.toFixed(3)).join(',')
 const nearby=sites.find(s=>distance(s)<1.8)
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
 el('hint').textContent=hint
 renderer.render(scene,camera)
}
function frame(now){
 if(session){
   session.tick(now)
   const s=session.info()
   bar.textContent=label()+'  /  '+current.name+(!s.owner&&s.phase!=='rest'?'  ·  공 진행 중':'  ·  F 캠퍼스 복귀')
   if(location.hash==='#qa')bar.dataset.info=JSON.stringify(s)
 }else if(active){
   acc+=Math.min(.12,Math.max(0,(now-last)/1000))
   while(acc>=dt){step(keys);acc-=dt}
   render()
 }
 last=now;requestAnimationFrame(frame)
}
render();requestAnimationFrame(frame)


