import {outdoor,floorAt,surfaces} from './surface.mjs'
import {studio,finish} from './studio.js'
import {sites as fields} from './world.js'
let art
export function cover(b){art.cover(b)}
export async function decorate(T,map){
 art=studio(T,await source('pitch'))
 return finish(T,map,art,fields)
}
import {handed} from './handed.js'
// Only immutable, digest-checked source snapshots enter this adapter.
import {build} from './world.js'
const sources={
 catch:['0e56a729265e5ffed616433ae929bab1aaea7bd9/research/catch-audio-085/pickup/qa-fixed/Catchball-0.8.5-Q-audio-pause.html','17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98'],
 pitch:['ece00acc79fe1c0051f26807b8bee16ff78a4ed8/bullpen-pitching/Bullpen-0.1.3.1-L9H29-3D.html','cb3db6f85d41ca01c851a9aeef76fbe2a0d6eb8b5527bb10a00b4945008917ab']
}
const verified=new Map()
function source(kind){
 if(!verified.has(kind))verified.set(kind,read(kind).catch(e=>{verified.delete(kind);throw e}))
 return verified.get(kind)
}
async function read(kind){
 const [path,digest]=sources[kind]
 const res=await fetch('https://raw.githubusercontent.com/jsw-aimanager/baseball-game/'+path)
 if(!res.ok)throw Error('HTTP '+res.status)
 const data=await res.arrayBuffer()
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),n=>n.toString(16).padStart(2,'0')).join('')
 if(hash!==digest)throw Error('원본 검증 실패')
 const html=compact(new TextDecoder().decode(data));return kind==="catch"?flatDriver(html):html
}
function adapt(code,pen,boxes,indoor,layers,origin){
 if(indoor)return handed(code,pen)
 code=outdoor(code,boxes,layers,origin)
   .replace('const player=makeRig(', 'bridge.backdrop(scene6,T,camera,renderer,sun);const player=makeRig(')
 if(pen)code=code.replace('group.add(mat);','group.add(mat);mat.userData.keep=true;')
   .replace(' apply27();\n}', ' apply27();for(const m of group.children)if(!m.userData.keep&&m!==mat&&Math.abs(m.position.y-.256)>.001)m.visible=false;\n}')
 if(!code.includes('const campus=')||!code.includes('bridge.backdrop'))throw Error('지원하지 않는 장면 구조')
 if(pen)code=code.replace('const arms=humanBodies.player.arms;', 'bridge.receiver(humanBodies.player,false);const arms=humanBodies.player.arms;')
 if(!pen)code=code.replace("if(h===humanBodies.partner){\n const head=sk.getBoneByName('Head')","if(h===humanBodies.partner && !bridge.dress){\n const head=sk.getBoneByName('Head')").replace('const arms=humanBodies.player.arms;', 'bridge.dress(humanBodies.player,true);bridge.dress(humanBodies.partner);const arms=humanBodies.player.arms;')
 return handed(code,pen)
}
function environment(host,root,body,head){
 const props=Object.create(null),bindings=[]
 let active=false
 function listen(target,type,fn,opts){
   const wrapped=e=>{
     if(!active)return
     const actual=e.composedPath()[0]
     // Window listeners in the standalone games compare event.target to their canvas.
     const local=e.target===host&&actual!==host?new Proxy(e,{get(event,k){
       if(k==='target')return actual
       const v=event[k];return typeof v==='function'?v.bind(event):v
     }}):e
     fn.call(target,local)
   }
   bindings.push({target,type,fn,wrapped,opts})
   target.addEventListener(type,wrapped,opts)
 }
 function remove(target,type,fn,opts){
   for(const b of bindings)if(b.target===target&&b.type===type&&b.fn===fn)target.removeEventListener(type,b.wrapped,opts)
 }
 const doc=new Proxy({body,head,documentElement:body,
   getElementById:id=>root.getElementById(id),querySelector:q=>root.querySelector(q),
   querySelectorAll:q=>root.querySelectorAll(q),
   get pointerLockElement(){return root.pointerLockElement},
   get activeElement(){return root.activeElement},
   addEventListener:(...a)=>listen(document,...a),removeEventListener:(...a)=>remove(document,...a)
 },{get:(t,k)=>k in t?t[k]:typeof document[k]==='function'?document[k].bind(document):document[k]})
 const scope=new Proxy(props,{
   has:(t,k)=>k in t||/^on[a-z]+$/.test(String(k)),
   get:(t,k)=>k in t?t[k]:window[k],
   set(t,k,v){
     if(/^on[a-z]+$/.test(String(k))&&typeof v==='function'){
       if(t[k])remove(window,k.slice(2),t[k])
       listen(window,k.slice(2),v)
     }
     t[k]=v;return true
   }
 })
 for(const node of root.querySelectorAll("[id]"))props[node.id]=node
 Object.assign(props,{model:root.getElementById("model"),window:scope,globalThis:scope,document:doc,
   addEventListener:(...a)=>listen(window,...a),removeEventListener:(...a)=>remove(window,...a)})
 return {scope,doc,enable(on){active=on;host.hidden=!on},
   destroy(){active=false;for(const b of bindings)b.target.removeEventListener(b.type,b.wrapped,b.opts);host.remove()}}
}
export async function load(site,solids,left,layers){
 const pen=site.kind==='pitch',sign=pen?-1:1,ox=site.x,oz=site.z-(pen?site.len:0)
 const boxes=solids.map(s=>[sign*(s.x-ox),s.y,sign*(s.z-oz),s.a,s.b,s.c,s.surface])
 const html=await source(site.kind)
 const parsed=new DOMParser().parseFromString(html,'text/html')
 const tags=[...parsed.scripts],mod=tags.pop()
 const host=document.createElement('div'),root=host.attachShadow({mode:'open'})
 const body=document.createElement('body'),head=document.createElement('div')
 host.style.cssText='position:fixed;inset:0;z-index:50;overflow:hidden'
 root.append(head,body)
 for(const style of parsed.head.querySelectorAll('style'))head.append(style.cloneNode(true))
 for(const tag of tags)tag.type='text/plain'
 mod.remove()
 body.append(...parsed.body.childNodes)
 document.body.append(host)
 const env=environment(host,root,body,head)
 const workers=new Set()
 const bridge={left,receiver:art.receiver,dress:art.dress,
   // Sweep from the start of each recorded motion, never through the other player.
   walk(f,m){
     const other=this.other?.()
     if(!other||(f.x===m.x&&f.z===m.z))return f
     const dx=f.x-m.x,dz=f.z-m.z,n=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.18))
     let x=m.x,z=m.z
     const free=(a,b)=>Math.hypot(a-other.x,.15-b-other.z)>.60&&
       !boxes.some(([cx,cy,cz,w,h,d])=>cy-h<1.84&&cy+h>0&&Math.abs(a-cx)<w+.28&&Math.abs(.15-b-cz)<d+.28)
     for(let i=0;i<n;i++){
       if(free(x+dx/n,z))x+=dx/n
       if(free(x,z+dz/n))z+=dz/n
     }
     return {...f,x,z}
   },
   backdrop(scene,T,camera,renderer,sun){
     for(const m of scene.children)if(!m.isLight&&!m.isCamera)m.visible=false
     camera.far=420;camera.updateProjectionMatrix()
     scene.background=new T.Color(0x83c1fa);scene.fog=new T.FogExp2(0xc6def1,.005)
     const map=new T.Group()
     map.rotation.y=pen?Math.PI:0
     map.position.set(-sign*ox,0,-sign*oz)
     build(map);finish(T,map,art,fields,site);scene.add(map)
     map.traverse(o=>{if(o.isInstancedMesh)o.castShadow=false})
     renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1
     if(oz>-40){
       sun.position.set(-40*sign,66,36*sign);sun.intensity=2.05
       Object.assign(sun.shadow.camera,{left:-28,right:28,top:30,bottom:-30,near:.1,far:150})
       sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.013
       for(const o of scene.children)if(o.isHemisphereLight){o.color.setHex(0xfffbf5);o.groundColor.setHex(0xb4bcce);o.intensity=1.8}
     }else map.traverse(o=>{if(o.isInstancedMesh)o.castShadow=false})
     scene.fog=new T.FogExp2(0xbcd9ec,.0035)
     
   }
 }
 try{
   const imports=[],bindings=[]
   const moduleCode=mod.textContent.replace(/^import (.*?) from '([^']+)';?/gm,(_,names,url)=>{
     const i=imports.push(import(url))-1
     bindings.push('const '+names.replace('* as ','')+'=libraries['+i+'];');return ''
   })
   env.doc.currentScript=root.getElementById('physics')
   env.scope.Worker=class extends Worker{constructor(...a){super(...a);workers.add(this)}terminate(){workers.delete(this);super.terminate()}}
   const common=tags.map(t=>t.textContent).join('\n;\n').replace(/requestAnimationFrame\(frame\);/g,'')
   const walking=site.nativeRoom?common:common.replace(/return (\{x:Math.max\([^\n]*?px\)\).*?\});/,'return bridge.walk($1,m);')
   const code='with(scope){return (function(){const {Math,Array,Number,Float32Array,Float64Array,Uint32Array,Uint8Array,Object,Set,Map,WeakMap,JSON,performance,Date,Promise,Error,Infinity,console}=window;\n'+walking+'\n;return (function(){\n'+bindings.join("")+adapt(moduleCode,pen,boxes,site.nativeRoom,layers,[ox,oz,sign])+
   `\nbridge.other=()=>partner.root.position;return {
      tick:real=>window.V06.tick(real),
      status:()=>({owner:ball?.owner,phase:ball?.phase}),info:()=>({left:bridge.left,release:bridge.release,playerGrip:arr(contactFrame('player','bare').position),partnerGrip:arr(contactFrame('partner','bare').position),partnerPocket:arr(contactFrame('partner').position),normal:arr(contactFrame('player').normal),menu:menuState,phase:ball?.phase,owner:ball?.owner,attachment:ball?.attachment,
        side:ball?.lastThrower,pos:ball?.p.toArray(),v:ball?.v.toArray(),time:sim,feet:feet(sim),
        yaw:cameraYaw,look:cameraLook,lock:document.pointerLockElement===canvas,glove:contactFrame('player').position.toArray(),action:actors.player.action?.kind,role:${pen?'role16.value':"'catchball'"}}),
      stop(){keys.clear();shiftKeys.clear();timedInput.clear();crouchHeld=false;
        if(menuState==='play')pauseGame()
        running=false;if(typeof audio!=='undefined')audio?.close?.();renderer.dispose();scene6.traverse(m=>{m.geometry?.dispose();m.material?.dispose?.()})
        renderer.forceContextLoss()
      }
   }})()})()}\n//# sourceURL=campus-${site.kind}.js`
   const native=new Function('scope','bridge','libraries',code)(env.scope,bridge,await Promise.all(imports))
   env.enable(true)
   return {...native,host,close(){
     env.enable(false)
     try{native.stop()}finally{for(const worker of workers)worker.terminate();env.destroy()}
   }}
 }catch(err){for(const w of workers)w.terminate();env.destroy();throw err}
}
// Read the same flat-ground skeleton, glove and planted gait used in Q.
// Keep the phase logic of the mound pitcher inside H29.
export async function players(T,scene,sites,layers){
 const q=await source('catch')
 const urls=[...q.matchAll(/import (.*?) from '([^']+)'/g)]
 async function module(name){return import(urls.find(m=>m[1].includes(name))[2])}
 const [{makeHuman},{makeRig},{walkSample,walkSwing},{makeWalkFeet}]=await Promise.all(
   ['makeHuman','makeRig','walkSample','makeWalkFeet'].map(module))
 const h=await source('pitch')
 const {makeHuman:receiver}=await import([...h.matchAll(/import (.*?) from '([^']+)'/g)].find(m=>m[1].includes('makeHuman'))[2])
 const sample=h.match(/samples=\{"step":"([^"]+)"/)[1]
 let context,clip,volume=.6**1.42
 function unlock(){
   if(!window.AudioContext)return
   try{
     if(!context){
       context=new AudioContext()
       const raw=atob(sample)
       clip=context.createBuffer(1,raw.length/2,48000)
       const dst=clip.getChannelData(0)
       for(let i=0;i<dst.length;i++)dst[i]=((raw.charCodeAt(2*i)|(raw.charCodeAt(2*i+1)<<8))<<16>>16)/32768
     }
     context.resume().catch(()=>{})
   }catch{volume=0}
 }
 // Existing foot-plant events, not a timer. Short early reflection inside.
 function playFoley(kind,level){
   if(kind!=='step'||!volume||context?.state!=='running'||!clip||!document.pointerLockElement||!vel.lengthSq())return
   const {x,z}=rig.root.position
   const m=surfaces[floorAt(layers,x,z)[4]]
   const room=Math.min(1,Math.max(0,(-38-z)/2))*Number(x>-14&&x<24&&z>-69)
   const src=context.createBufferSource(),gain=context.createGain()
   src.buffer=clip;src.playbackRate.value=m.step;gain.gain.value=volume*level*.72
   src.connect(gain).connect(context.destination)
   if(room){
     const delay=context.createDelay(.1),reflection=context.createGain()
     delay.delayTime.value=.032;reflection.gain.value=.145*room
     gain.connect(delay).connect(reflection).connect(context.destination)
   }
   src.start()
 }
 const support=q.slice(q.indexOf('const footState=new WeakMap();'),q.indexOf('// C changes the stance'))
 const feet=new Function('playFoley','T','walkSample','walkSwing','makeWalkFeet',
   q.match(/const walkFeet=makeWalkFeet[^\n]+/)[0]+'\n'+q.match(/const V=v=>new T.Vector3[^\n]+/)[0]+
   '\nlet sim,player;\n'+support+
   '\nreturn (r,v,dt,t)=>{player=r;sim=t;return plantFeet(r,v,dt,0,true)}')(playFoley,T,walkSample,walkSwing,makeWalkFeet)
 function athlete(first,color,catcher=false){
   const rig=makeRig(color)
   rig.root.scale.setScalar(.96)
   rig.root.traverse(m=>{if(!m.isMesh)return;let n=m;while(n&&n!==rig.glove)n=n.parent;if(!n)m.visible=false})
   const human=catcher?receiver(rig,color,true):makeHuman(rig,color,first)
   if(catcher){human.root.traverse(o=>{if(o.isMesh)o.layers.set(0)});human.arms.visible=false;art.receiver(human,true)}
   else art.dress(human,first)
   rig.glove.scale.setScalar(.82);rig.pocket.position.z=.034-.0366/(.96*.82)
   scene.add(rig.root)
   return {rig,human}
 }
 const waiting=[]
 for(const site of sites){
   const low=site.kind==="pitch"?1:0,{rig,human}=athlete(false,0x9e2032,!!low)
   rig.root.position.set(site.x,0,site.z-site.len-.19)
   rig.root.rotation.y=Math.PI
   rig.pose(0,{low})
   if(low)rig.recv9={point:new T.Vector3(site.x,.86,rig.root.position.z+.57),normal:new T.Vector3(0,0,1)}
   human.pose({dt:.016,reset:true,low});waiting.push(rig.root)
 }
 const {rig,human}=athlete(true,0x9e2032)
 const last=new T.Vector3(),vel=new T.Vector3()
 let before=0
 function pose(p,ball,left){
   for(const npc of waiting)npc.visible=Math.hypot(npc.position.x-p.x,npc.position.z-p.z)<42
   const t=performance.now(),dt=Math.min(.08,Math.max(.002,(t-before)/1000))
   human.root.scale.x=1;human.root.updateMatrixWorld(true)
   rig.root.rotation.y=p.yaw
   rig.root.position.set(p.x,0,p.z)
   vel.copy(rig.root.position).sub(last).multiplyScalar(before?1/dt:0)
   last.copy(rig.root.position)
   rig.pose(t/1000,{low:0,player25:true,walk:0})
   rig.bones.neck.rotation.x=p.tilt*.45
   const gait=feet(rig,vel,dt,t)
   if(gait)rig.bones.Rupper_arm.rotation.x+=gait.weight*gait.freeArm*.75
   rig.root.updateMatrixWorld(true)
   human.pose({dt,reset:!before,receiving:false,headPitch:p.tilt,hasBall:p.held,gripGoal:p.held?rig.grip.getWorldPosition(new T.Vector3()):null})
   human.root.scale.x=left?1:-1;human.root.updateMatrixWorld(true)
   rig.root.position.y=p.surface||0;rig.root.updateMatrixWorld(true)
   if(p.held)human.visibleGrip.getWorldPosition(ball.position)
   before=t
 }
 pose.unlock=unlock
 pose.settings=root=>{
   const control=id=>root.querySelector('#'+id)
   if(control('foleyVolume'))volume=control('foleyMute')?.checked||!control('foley-step')?.checked?0:(Number(control('foleyVolume').value)/100)**1.42
 }
 return pose
}
// Keep long embedded module URLs out of browser stack traces. Reuse the
// verified module graph across role changes. Only import specifiers change.
const moduleURLs=new Map()
function compact(source){
 return source.replace(/(import [^'\n]+ from ')(data:text\/javascript;base64,[A-Za-z0-9+/=]+)'/g,(_,prefix,url)=>{
   if(!moduleURLs.has(url)){
     const bytes=Uint8Array.from(atob(url.slice(url.indexOf(',')+1)),c=>c.charCodeAt(0))
     const js=compact(new TextDecoder().decode(bytes))
     moduleURLs.set(url,URL.createObjectURL(new Blob([js],{type:'text/javascript'})))
   }
   return prefix+moduleURLs.get(url)+"'"
 })
}


// Use H29's MPFB driver in both fields. The first-person skin flag and
// catcher-specific stance are independent for a fielder. Keep Q's pocket.
async function flatDriver(q){
 const h=await source('pitch')
 const human=/import \{makeHuman\} from '([^']+)'/
 const url=human.exec(h)[1]
 const code=await (await fetch(url)).text()
 const lines=code.split('\n')
 if(!lines[170].includes('if (arms)')||!lines[726].includes('root.scale.x=-1'))throw Error('H29 동작 원본 확인 필요')
 // Leave the foreground skin in place, with no catcher shell or mirrored socket.
 lines.fill('',170,209)
 lines[726]=''
 for(let i=0;i<lines.length;i++){
   const n=i+1
   if(n===300||n===478||n===490||n===519||n===549||n===552||n===637||n===678||n===717)
     lines[i]=lines[i].replace(/\barms\b/g,'catcher')
 }
 const flat='const catcher=false;\n'+lines.join('\n')
   .replace('unmirror(fieldGoal.position)','fieldGoal.position.clone()')
   .replace('const pitch=!arms&&rig.penHeight;', 'const pitch=false;')
 const next=URL.createObjectURL(new Blob([flat],{type:'text/javascript'}))
 return q.replace(human.exec(q)[1],next)
}

