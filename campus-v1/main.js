import * as T from '../game/v05-release/vendor/three.module.js'
import {build,profile,sites} from './world.js'
import {game,dt} from './play.js'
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
const {p,step,action,release,pickup,distance}=game(sites,world.solids)
function resize(){
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setSize(innerWidth,innerHeight)
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix()
}
resize();addEventListener('resize',resize)
function oval(parent,color,x,y,z,a,b,c){
 const mesh=new T.Mesh(new T.SphereGeometry(1,16,12),new T.MeshStandardMaterial({color}))
 mesh.scale.set(a,b,c);mesh.position.set(x,y,z);parent.add(mesh);return mesh
}
function player(){
 const group=new T.Group()
 for(const s of [-1,1]){
   oval(group,0xe9e9e4,s*.13,.48,0,.106,.48,.12)
   oval(group,profile.navy,s*.13,.07,.06,.12,.08,.2)
   oval(group,profile.navy,s*.24,1.22,0,.089,.29,.12)
 }
 oval(group,profile.navy,0,1.15,0,.25,.39,.17)
 oval(group,0xca8966,0,1.64,0,.124,.16,.14)
 oval(group,profile.navy,0,1.75,.024,.15,.09,.174)
 oval(group,profile.navy,0,1.72,.14,.14,.02,.12)
 oval(group,0x91472a,0,1.4,.19,.155,.164,.08)
 return group
}
sites.forEach(site=>{
 const model=world.asset('partner',site)||player()
 model.position.set(site.x,0,site.z-site.len-.19)
 if(site.kind==='pitch')model.scale.y=.77
 scene.add(model)
})
const glove=world.asset('glove')||new T.Group()
if(!glove.children.length&&!glove.isMesh){
 oval(glove,0x683523,0,0,0,.106,.095,.052)
 for(let i=0;i<5;i++){
   const a=(i-2)*.46
   oval(glove,0x96522e,.096*Math.sin(a),.104*Math.cos(a),-.012,.034,.079,.042).rotation.z=-a
 }
}
camera.add(glove)
const baseball=oval(scene,0xfffaed,0,0,0,.0366,.0366,.0366)
const seam=new T.Mesh(new T.TorusGeometry(.83,.025,5,32),new T.MeshBasicMaterial({color:0xa12428}))
seam.position.z=.55;baseball.add(seam)
let active=false,drag=false,armed=false,acc=0,last=0,sensitivity=.002
let lockX,lockY
const keys=new Set()
function reset(){
 keys.clear();armed=drag=false;p.reach=0;active=false;acc=0
 el('welcome').hidden=false
 el('welcome').innerHTML='<strong>클릭해서 '+(last?'계속하기':'운동장 입장')+'</strong>축구장 → 야외 3레인 → 오른쪽 출입문<br>Space 달리기　[ ] 감도　잠금 불가 시 우클릭 드래그'
}
function resume(){active=true;el('welcome').hidden=true;last=performance.now()}
reset()
canvas.oncontextmenu=e=>e.preventDefault()
canvas.onmousedown=async e=>{
 if(!active){
   lockX=e.clientX;lockY=e.clientY
   try{await canvas.requestPointerLock()}catch{resume()}
   if(!canvas.requestPointerLock)resume()
   return
 }
 if(e.button===2)drag=true
 if(e.button===0)armed=!!p.site&&p.held
}
document.onpointerlockchange=()=>document.pointerLockElement?resume():reset()
document.onpointerlockerror=resume
addEventListener('blur',()=>{if(document.pointerLockElement)document.exitPointerLock();reset()})
addEventListener('mouseup',e=>{
 if(e.button===2)drag=false
 if(e.button===0){if(active&&armed)release();armed=false}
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
   case 'KeyF':armed=false;action();break
   case 'KeyC':if(p.site)p.low=!p.low;break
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
 glove.position.set(p.reach?-.055:-.32,p.reach?-.2:-.35,-.55)
 baseball.visible=p.held||!!p.ball
 if(p.held)baseball.position.set(.22,-.18,-.42).applyQuaternion(camera.quaternion).add(camera.position)
 else if(p.ball)baseball.position.fromArray(p.ball.state.p)
 dome.position.copy(camera.position)
 canvas.dataset.returnTime=p.ball?.back?p.ball.state.t:0
 canvas.dataset.pose=[p.x,p.eye,p.z,p.yaw,p.tilt].map(n=>n.toFixed(3)).join(',')
 const nearby=sites.find(s=>distance(s)<1.8)
 const area=p.x<-39?'야구장':p.z<-39?'훈련센터':p.z<-7?'야외 불펜':'축구장'
 el('zone').textContent=p.site?.name||area+'  /  자유 이동'
 el('score').textContent='포구 '+p.caught+'　투구 '+p.pitches+'　감도 '+Math.round(sensitivity*4000)
 let hint=p.site?'왼쪽 클릭 후 놓기 · Shift 포구 · C 낮은 자세':nearby?'F  '+nearby.name+' 시작':p.z>-9?'트랙 너머 중앙 흙길로 이동':p.z>-39?'흰 발판에서 F  ·  그물 오른쪽 길로 훈련동 진입':'실내 흙길에서 F'
 if(p.site&&p.held&&distance(p.site)>.36)hint='발판 중심까지 '+distance(p.site).toFixed(1)+' m · X 미세 이동 · 클릭 후 놓기'
 if(p.ball?.loose){
   const [x,y,z]=p.ball.state.p
   const a=Math.atan2(x-p.x,p.z-z)+p.yaw
   const arrow='↑↗→↘↓↙←↖'[(Math.round(a*4/Math.PI)%8+8)%8]
   hint=p.ball.out?'장외 · B 예비공':arrow+' 공 '+Math.hypot(x-p.x,z-p.z).toFixed(1)+' m  ·  근처에서 E / Q 회수'
 }else if(p.returnIn>0)hint='파트너 포구 · 돌아오는 공에 Shift'
 else if(p.ball?.back)hint=p.ball.state.t>.31?'지금 Shift 포구':'돌아오는 공 · Shift 준비'
 else if(p.ball)hint='송구 중'
 else if(p.ttl>0&&!p.site)hint=p.msg
 el('hint').textContent=hint
 renderer.render(scene,camera)
}
function frame(now){
 if(active){
   acc+=Math.min(.12,Math.max(0,(now-last)/1000))
   while(acc>=dt){step(keys);acc-=dt}
   render()
 }
 last=now;requestAnimationFrame(frame)
}
render();requestAnimationFrame(frame)

