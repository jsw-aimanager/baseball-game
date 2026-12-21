import * as T from '../game/v05-release/vendor/three.module.js'
export const profile = { sky:0x71b7f6, sun:[-40,66,36], navy:0x173759, turf:0x459466, clay:0xb26040 }
export const sites = [
 {x:0,z:33,len:16,name:'축구장 · 캐치볼',kind:'catch'},
 ...[-5,0,5].map((x,i)=>({x,z:-11,len:19.3,name:'야외 불펜 '+(i+1),kind:'pitch'})),
 {x:9,z:-44,nativeRoom:true,len:19.3,name:'실내 불펜',kind:'pitch'}
]
export function build(scene, asset = ()=>null){
 const {navy,clay}=profile, white=0xfff9ea, steel=0x546574
 const layers=[],solids=[], batches=new Map(), cube=new T.BoxGeometry(), crown=new T.IcosahedronGeometry(1,1)
 function put(g,color,x,y,z,w,h,d,turn=0,surface=null){
   const key=g.uuid+color+surface
   if(!batches.has(key)) batches.set(key,{g,color,surface,ms:[]})
   const m=new T.Matrix4().makeRotationY(turn).scale(new T.Vector3(w,h,d)).setPosition(x,y,z)
   batches.get(key).ms.push(m)
 }
 const box=(...a)=>put(cube,...a)
 function wall(color,x,y,z,w,h,d){
   box(color,x,y,z,w,h,d)
   solid(x,y,z,w,h,d)
 }
 function solid(x,y,z,w,h,d,soft=false,surface=soft?"net":"hard"){
   solids.push({x,y,z,a:w/2,b:h/2,c:d/2,soft,surface})
 }
 function patch(color,x,z,w,d,y=.01,turn=0,surface=null){
   box(color,x,y,z,w,.012,d,turn,surface)
   if(surface)layers.push([x,z,w/2,d/2,surface,Math.max(0,y+.006)])
 }
 function circle(x,z,r,color,y=.04,start=0,arc=Math.PI*2,width=.11,surface=null){
   if(surface)layers.push([x,z,r-width,r,surface,y,[start,arc]])
   const mesh=new T.Mesh(new T.RingGeometry(r-width,r,96,1,start,arc),new T.MeshBasicMaterial({color,side:T.DoubleSide}))
   mesh.userData.surface=surface;mesh.rotation.x=-Math.PI/2;mesh.position.set(x,y,z);scene.add(mesh)
 }
 function label(text,x,y,z,w,h,rot=0){
   const c=document.createElement('canvas');c.width=768;c.height=144
   const ctx=c.getContext('2d');ctx.fillStyle='#122c45';ctx.fillRect(0,0,768,144)
   ctx.fillStyle='#cdf27b';ctx.fillRect(0,0,14,144);ctx.fillStyle='white';ctx.font='bold 74px sans-serif';ctx.textAlign='center';ctx.fillText(text,384,99,720)
   const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace
   const sign=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex}))
   sign.position.set(x,y,z);sign.rotation.y=rot;scene.add(sign)
 }
 function net(x,z,length,h,side=false){
   const beam=(i,y,w,b,color=steel)=>box(color,x+(side?0:i),y,z+(side?i:0),side?.05:w,b,side?w:.05)
   solid(x,h/2,z,side?.006:length,h,side?length:.006,true)
   const count=Math.ceil(length/3)
   for(let i=0;i<=count;i++){
     const t=length*(i/count-.5)
     beam(t,h/2,.095,h)
     solid(x+(side?0:t),h/2,z+(side?t:0),side?.05:.095,h,side?.095:.05)
   }
   solid(x,h,z,side?.05:length,.07,side?length:.05)
   beam(0,h,length,.07)
   const cv=document.createElement('canvas');cv.width=cv.height=64
   const ctx=cv.getContext('2d');ctx.fillStyle='#163743';ctx.fillRect(0,0,4,64);ctx.fillRect(0,0,64,4)
   const tex=new T.CanvasTexture(cv);tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(length*6,h*6)
   const mesh=new T.Mesh(new T.PlaneGeometry(length,h),new T.MeshBasicMaterial({map:tex,side:T.DoubleSide,transparent:true,depthWrite:false,opacity:.68}))
   mesh.position.set(x,h/2,z);mesh.rotation.y=side?Math.PI/2:0;scene.add(mesh)
 }
 function bench(x,z){
   wall(0xae7141,x,.45,z,4,.12,.55)
   for(const i of [-1.6,1.6])wall(steel,x+i,.21,z,.14,.42,.44)
 }
 patch(0x73a25b,-42,0,490,490,-.04,0,'turf')
 for(const z of [-81,65])wall(steel,-41,1.5,z,212,3,.25)
 for(const x of [-147,65])wall(steel,x,1.5,-8,.25,3,146)
 for(let i=0;i<76;i++){
   const a=i*2.4
   put(crown,0x73958d,178*Math.sin(a)-35,-6,158*Math.cos(a),42,16+i%19,31)
 }
 patch(0x505965,48,-8,6,144,.01,0,'concrete')
 patch(0xc3beb2,42,-8,6,144,.01,0,'concrete')
 for(let i=-78;i<64;i++)patch(0x9f9d93,42,i,6,.03,.021)
 for(let i=-74;i<=61;i+=7){
   wall(0x755743,44,1.7,i,.36,3.4,.36)
   put(crown,i%3?0x558343:0x7ca246,44,4,i,2.8,2.4,2.8)
   // The spring trees are scenery beyond the south perimeter. Keep
   // both trunks and foliage outside every reachable recovery path.
   const x=i-38,z=72+1.5*Math.sin(i),y=5.7+.48*Math.cos(i)
   box(0x795134,x,y*.5,z,.36,y,.36)
   for(let j=0;j<5;j++){
     const angle=i+j*2.4,r=j===0?0:1.7
     put(crown,0xf5cbd2,x+Math.cos(angle)*r,y+(j===0?1:.36*Math.sin(angle)),z+r*Math.sin(angle),2.35,1.7,2.3)
   }
 }
 wall(white,57,8,17,11,16,66)
 for(let f=0;f<4;f++){
   box(navy,51.4,3.4+4*f,17,.45,.84,66)
   for(let z=-14;z<49;z+=3)box(0x385d73,51.4,1.8+4*f,z,.3,2.1,2.6)
 }
 label('한빛고등학교',51,14,17,12,2,-Math.PI/2)
 // Stadium-shaped track with two straights and two semicircles.
 for(const s of [-1,1]){
   patch(0xb95039,0,20+s*25,26,4,.01,0,'track')
   circle(s*13,20,27,0xb95039,.011,s>0?-Math.PI/2:Math.PI/2,Math.PI,4,'track')
   for(let i=0;i<4;i++){
     patch(white,0,20+s*(23.4+i),26,.055,.03)
     circle(s*13,20,23.4+i,white,.031,s>0?-Math.PI/2:Math.PI/2,Math.PI,.055)
   }
   net(36*s,20,19,7,true)
   net(33*s,20,7.4,2.5,true)
   for(const k of [-1,1]){
     wall(white,31*s,1.25,20+k*3.7,.13,2.5,.13)
     patch(white,0,20+k*17,62,.1,.04)
     patch(white,s*25,20+k*9,12,.1,.04)
   }
   wall(white,s*31,2.5,20,.13,.12,7.5)
   patch(white,s*31,20,.12,34,.04)
   patch(white,s*19,20,.12,18,.04)
 }
 patch(0xc89a68,0,20,64,36,.015,0,'clay')
 for(let i=0;i<16;i++)patch(i%2?profile.turf:0x4d9d69,i*3.9-29.25,20,3.9,34.6,.025,0,'turf')
 patch(white,0,20,.11,34,.04);circle(0,20,6,white,.045)
 net(-21,-7,36,1.3);net(21,-7,36,1.3)
 label('↑  불펜    /    훈련동',5,1.45,-6.9,4,.78)
 patch(0xbcb9a8,0,-8,6,2,.01,0,'concrete')
 for(let i=0;i<4;i++)patch(white,11,-3.4-i,1,.12,.05)
 for(let i=0;i<6;i++)box(0xf39535,17,-.02,-5+i*.85,.22,.33,.22)
 // Diamond and side entrance
 patch(0x398654,-92,-6,105,126,.01,0,'turf')
 net(-39,21,76,3,true);net(-39,-52,56,3,true)
 circle(-91,29,36,clay,.025,Math.PI*.25,Math.PI*.5,36,'clay')
 for(const s of [-1,1]){
   patch(white,-91+s*25,4,.13,71,.045,-s*Math.PI/4)
   patch(white,-91+s*14,15,.56,.56,.05)
 }
 patch(white,-91,1,.56,.56,.05);patch(white,-91,29,.5,.5,.05)
 wall(navy,-49,3,-10,14,.35,5);bench(-49,-11);bench(-44,-11)
 for(const x of [-55,-43])wall(steel,x,1.5,-12,.2,3,.2)
 // Outdoor and indoor lanes
 patch(clay,0,-20.75,15,23,.01,0,'clay')
 net(0,-32,15,6)
 for(const site of sites){
   if(site.nativeRoom)continue
   const {x,z,kind}=site
   circle(x,z,.45,0xf6dc79,.06,0,Math.PI*2,.043)
   if(kind==='catch')continue
   patch(clay,x,z-9.3,4.7,22,.024,0,'clay')
   patch(white,x,z,.61,.152,.045)
   patch(white,x,z-18.4404,.432,.432,.047)
   for(const s of [-1,1])patch(white,x+s*2.29,z-9.5,.05,22,.04)
 }
 wall(steel,-7,.8,-31,.12,1.6,.12);wall(navy,-7,1.65,-31,.55,.3,.4)
 wall(navy,-2,3.55,-36,16,.18,5)
 for(const x of [-9,5])wall(steel,x,1.8,-35,.16,3.6,.16)
 bench(0,-37);bench(-5,-37)
 patch(0xc3c0af,9,-24,3,31,.01,0,'concrete')
 // Hall, small open door and closed sliding door
 patch(0x959895,5,-54,38,30,-.012,0,'concrete')
 wall(navy,5,7,-54,38.5,.35,30.5)
 wall(steel,5,3.5,-69,38,7,.25);wall(steel,24,3.5,-54,.25,7,30)
 wall(white,-14,.55,-54,.25,1.1,30);wall(white,-14,5.7,-54,.25,2.6,30)
 solid(-14,2.75,-54,.1,3.3,30)
 const windowGlass=new T.Mesh(new T.BoxGeometry(.1,3.3,30),new T.MeshStandardMaterial({color:0x84bed4,transparent:true,opacity:.18}))
 windowGlass.position.set(-14,2.75,-54);scene.add(windowGlass)
 for(let z=-44;z>-69;z-=5){
   box(steel,5,6.59,z,38,.38,.18)
   for(let x=-8;x<=20;x+=9)box(white,x,6.32,z,4,.16,.5)
 }
 for(let z=-69;z<=-39;z+=3)box(steel,-14,2.75,z,.22,3.3,.11)
 for(const [x,w] of [[-3,22],[17,14]])wall(0xdee4e2,x,3.5,-39,w,7,.3)
 wall(navy,9,5,-39,2,4,.32)
 for(let x=-13;x<24;x+=.5)if(x<8||x>10)box(0xa4b2bc,x,3.5,-38.81,.055,7,.08)
 wall(steel,3,2.25,-38.69,8,4.5,.15)
 box(navy,3,2.25,-38.58,.08,4.5,.12)
 label('BASEBALL    /    훈련센터',5,5.65,-38.5,12,1.68)
 label('출입구',9,3.5,-38.65,2,.6)
 bench(4,-41)
 for(let i=0;i<6;i++)wall(i%2?navy:steel,-3+i,.95,-40,.92,1.9,.65)
 patch(0x364755,-7,-59,12,16,.025,0,'track')
 for(let i=0;i<3;i++){
   wall(steel,-8,.6,-54-4*i,3,.12,.13)
   for(const s of [-1,1])wall(0x202633,-8+s*1.25,.6,-54-4*i,.36,1,.75)
 }
 patch(0x55ada7,-7,-46,10,7,.025,0,'track')
 // The 7 m net and outer shell replace the old 5 m lane.
 for(const sign of [-1,1]){
   solid(9+sign*3.67,3,-53.65,.40,6,25.30)
   solid(9+sign*2.5,3,-41.095,3,6,.22)
 }
 solid(9,4.5,-41.095,2,3,.22)
 solid(9,3,-66.395,8,6,.22)
 solid(9,5.95,-53.65,8,.1,25.8)
 for(const x of [19])net(x,-54,23,5,true)
 net(16,-65.5,6,5)
 patch(0x34785b,16,-54,5.9,22,.025,0,'turf')
 label('BATTING',15,4,-65.3,5,.9)
 for(const {g,color,ms,surface} of batches.values()){
   const mesh=new T.InstancedMesh(g,new T.MeshStandardMaterial({color,roughness:.87}),ms.length)
   mesh.userData.surface=surface;ms.forEach((m,i)=>mesh.setMatrixAt(i,m));mesh.castShadow=mesh.receiveShadow=true;scene.add(mesh)
 }
 for(const x of [-5,0,5])solid(x,.45,-31.92,4.96,.90,.056,false,'pad')
 for(let i=0;i<5;i++)solid(19,.45,-44.8-i*4.6,.067,.90,4.58,false,'pad')
 layers.push([9,-53.65,3.5,12.65,'turf',0])
 return {solids,asset,layers}
}
