import {mittArt,skin} from './art.js'
import {roomDetail} from "./room.js"
import {fitBack} from './kit.js'
import {tailor} from './uniform.js'
import {outdoor,floorAt,surfaces} from './surface.mjs'
import {studio,finish} from './studio.js'
import {sites as fields} from './world.js'
import * as Three from '../game/v05-release/vendor/three.module.js'
import {clothes} from './clothes.js'
import {handed} from './handed.js'
// Only immutable, digest-checked source snapshots enter this adapter.
import {build} from './world.js'
import {take} from './approach.js'
const plans=new WeakMap()
export async function prepare(kind,data){
 if(!plans.has(data)){
   const plan=(async()=>{
     const html=compact(new TextDecoder().decode(data))
     const text=kind==='catch'?await flatDriver(html):html
     const template=new DOMParser().parseFromString(text,'text/html')
     const mod=[...template.scripts].pop()
   const imports=[],bindings=[]
   const moduleCode=mod.textContent.replace(/^import (.*?) from '([^']+)';?/gm,(_,names,url)=>{
     const i=imports.push(import(url))-1
     bindings.push('const '+names.replace('* as ','')+'=libraries['+i+'];');return ''
   })
     mod.remove()
     for(const tag of template.scripts)tag.type='text/plain'
     const libraries=await Promise.all(imports)
     return {template,moduleCode,bindings,libraries}
   })()
   plans.set(data,plan)
   plan.catch(()=>plans.delete(data))
 }
 return plans.get(data)
}
function adapt(code,pen,boxes,indoor,layers,origin){
 code=code.replace('Math.min(1.5,devicePixelRatio)','Math.min(bridge.pixelCap,devicePixelRatio)')
 if(pen)code=fitBack(tailor(code))
 if(pen)code=code.replace('const arms=humanBodies.player.arms;', 'bridge.receiver(humanBodies.player,false);const arms=humanBodies.player.arms;')
 if(indoor){
   code=code.replace('  g.userData.fold7(.91,0);','  g.userData.fold7(.91,0);bridge.mittArt(T,g,bend7,bowl,pt);').replace(' switch28(lens);',' switch28(lens);bridge.skin(T,partner);')
   const anchor=' apply27();\n}'
   if(!code.includes(anchor))throw Error('H29 room mismatch')
   return handed(code.replace(anchor,' bridge.room(T,group,turf,faces);'+anchor),pen)
 }
 code=outdoor(code,boxes,layers,origin)
   .replace('const player=makeRig(', 'bridge.backdrop(scene6,T,camera,renderer,sun);const player=makeRig(')
 if(pen)code=code.replace('group.add(mat);','group.add(mat);mat.userData.keep=true;')
   .replace(' apply27();\n}', ' apply27();for(const m of group.children)if(!m.userData.keep&&m!==mat&&Math.abs(m.position.y-.256)>.001)m.visible=false;\n}')
 if(!code.includes('const campus=')||!code.includes('bridge.backdrop'))throw Error('지원하지 않는 장면 구조')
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
export async function load(site,solids,left,layers,signal,progress,detach,role){
 const pen=site.kind==='pitch',sign=pen?-1:1,ox=site.x,oz=site.z-(pen?site.len:0)
 const boxes=solids.map(s=>[sign*(s.x-ox),s.y,sign*(s.z-oz),s.a,s.b,s.c,s.surface])
 const data=await take(site.kind,signal)
 signal.throwIfAborted()
 const {template,moduleCode,bindings,libraries}=await prepare(site.kind,data)
 signal.throwIfAborted()
 await progress('선수와 장비 준비 중')
 const art=Object.assign(studio(Three),clothes(Three))
 const parsed=template.cloneNode(true),tags=[...parsed.scripts]
 const host=document.createElement('div'),root=host.attachShadow({mode:'open'})
 const body=document.createElement('body'),head=document.createElement('div')
 host.style.cssText='position:fixed;inset:0;z-index:50;overflow:hidden'
 root.append(head,body)
 for(const style of parsed.head.querySelectorAll('style'))head.append(style.cloneNode(true))

 body.append(...parsed.body.childNodes)
 host.hidden=true;document.body.append(host)
 const env=environment(host,root,body,head)
 const life=lifetime(env.scope)
 const bridge={mittArt,skin,left,room:roomDetail,pixelCap:Number(document.getElementById("pixels").value),gpu:life.gpu,watch:life.watch,receiver:art.receiver,dress:art.dress,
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
   env.doc.currentScript=root.getElementById('physics')


   signal.throwIfAborted()
   await progress('훈련장 연결 중')
   const common=tags.map(t=>t.textContent).join('\n;\n').replace(/requestAnimationFrame\(frame\);/g,'')
   const tracked=common.replace(/const gpu=(sprite\.getContext\('webgl',\{[^}]+\}\));/,'const gpu=bridge.watch($1);')
   const walking=site.nativeRoom?tracked:tracked.replace(/return (\{x:Math.max\([^\n]*?px\)\).*?\});/,'return bridge.walk($1,m);')
   const code='with(scope){return (function(){const {Math,Array,Number,Float32Array,Float64Array,Uint32Array,Uint8Array,Object,Set,Map,WeakMap,JSON,performance,Date,Promise,Error,Infinity,console}=window;\n'+walking+'\n;return (function(){\n'+bindings.join("")+adapt(moduleCode,pen,boxes,site.nativeRoom,layers,[ox,oz,sign]).replace("renderer=new T.WebGLRenderer({antialias:true})","renderer=bridge.renderer").replace("document.body.append(renderer.domElement);","").replace(/new T\.WebGLRenderer\(\{[^}]*\}\)/g,'bridge.gpu($&)')+
   `\nbridge.other=()=>partner.root.position;return {
      async begin(role){
       if(menuState!=='home'||document.hidden)throw Error('훈련 화면을 활성화하세요')
       const selector=document.getElementById('role16')
       if(selector)selector.value=role
       readPitchSettings('player');readPitchSettings('partner')
       if(bridge.locked){
         try{await canvas.requestPointerLock()}catch{}
       }
       if(typeof setFreePointer==='function')setFreePointer(document.pointerLockElement!==canvas)
       start()
       if(menuState!=='play')throw Error('훈련을 시작하지 못했습니다')
       canvas.focus();wakeFoley()
      },
      tick:real=>window.V06.tick(real),
      status:()=>({owner:ball?.owner,phase:ball?.phase}),info:()=>({left:bridge.left,release:bridge.release,playerGrip:arr(contactFrame('player','bare').position),partnerGrip:arr(contactFrame('partner','bare').position),partnerPocket:arr(contactFrame('partner').position),normal:arr(contactFrame('player').normal),menu:menuState,phase:ball?.phase,owner:ball?.owner,attachment:ball?.attachment,
        side:ball?.lastThrower,pos:ball?.p.toArray(),v:ball?.v.toArray(),time:sim,feet:feet(sim),
        yaw:cameraYaw,look:cameraLook,lock:document.pointerLockElement===canvas,glove:contactFrame('player').position.toArray(),action:actors.player.action?.kind,role:${pen?'role16.value':"'catchball'"}}),
      stop(){keys.clear();shiftKeys.clear();timedInput.clear();crouchHeld=false;
        if(menuState==='play')pauseGame()
        running=false;const freed=new Set()
        scene6.traverse(m=>{
         m.geometry?.dispose();m.shadow?.dispose()
         for(const mat of [m.material].flat())if(mat&&!freed.has(mat)){
           freed.add(mat);for(const texture of Object.values(mat))if(texture?.isTexture)texture.dispose()
           mat.dispose?.()
         }
        })

      }
   }})()})()}\n//# sourceURL=campus-${site.kind}.js`
   const factory=new Function('scope','bridge','libraries',code)
   bridge.renderer=detach()
   const native=factory(env.scope,bridge,libraries)
   signal.throwIfAborted()
   // Hide the standalone menu until start() has set play state.
   host.style.visibility='hidden';host.hidden=false
   bridge.locked=!!document.pointerLockElement
   await native.begin(role)
   body.append(bridge.renderer.domElement)
   signal.throwIfAborted();env.enable(true);host.style.visibility='visible'
   return {...native,host,close(){
     env.enable(false)
     try{native.stop()}finally{life.close();env.destroy()}
   }}
 }catch(err){life.close();env.destroy();throw err}
}
// Keep long embedded module URLs out of browser stack traces. Reuse the
// verified module graph across role changes. Only import specifiers change.
const moduleURLs=new Map()
function compact(source){
 return source.replace(/(import [^'\n]+ from ')(data:text\/javascript;base64,[A-Za-z0-9+/=]+)'/g,(_,prefix,url)=>{
   if(!moduleURLs.has(url)){
     const encoded=url.slice(url.indexOf(',')+1)
     const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(encoded):Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
     // Both SHA-verified games embed exactly our Three.js r170 distribution.
     const js=compact(new TextDecoder().decode(bytes))
     if(bytes.length===1314681&&js.includes("const REVISION = '170';")){
       moduleURLs.set(url,new URL('../game/v05-release/vendor/three.module.js',import.meta.url).href)
       return prefix+moduleURLs.get(url)+"'"
     }
     moduleURLs.set(url,URL.createObjectURL(new Blob([js],{type:'text/javascript'})))
   }
   return prefix+moduleURLs.get(url)+"'"
 })
}


// Use H29's MPFB driver in both fields. The first-person skin flag and
// catcher-specific stance are independent for a fielder. Keep Q's pocket.
async function flatDriver(q){
 const {driver}=await import('./fielder.js')
 const human=/import \{makeHuman\} from '([^']+)'/
 const url=human.exec(q)[1]
 const code=await (await fetch(url)).text()
 const lines=[...code.split('\n').slice(0,2),...driver.split('\n')]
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
 if(!moduleURLs.has('flat'))moduleURLs.set('flat',URL.createObjectURL(new Blob([flat],{type:'text/javascript'})))
 const next=moduleURLs.get('flat')
 return q.replace(human.exec(q)[1],next)
}

// All standalone timers, workers and audio belong to this mount.
function lifetime(scope){
 const clean=[],timers=new Set(),frames=new Set(),urls=new Set()
 let closed=false
 const own=fn=>{if(closed)fn();else clean.push(fn)}
 const cancel=id=>{timers.delete(id);window.clearTimeout(id)}
 Object.assign(scope,{
   setTimeout(fn,t,...args){
     if(closed)return
     const id=window.setTimeout(()=>{timers.delete(id);if(!closed)fn(...args)},t)
     timers.add(id);return id
   },
   setInterval(fn,t,...args){
     if(closed)return
     const id=window.setInterval(fn,t,...args);timers.add(id);return id
   },
   clearInterval:cancel,clearTimeout:cancel,
   requestAnimationFrame(fn){
     if(closed)return
     const id=window.requestAnimationFrame(t=>{frames.delete(id);if(!closed)fn(t)})
     frames.add(id);return id
   },
   cancelAnimationFrame(id){frames.delete(id);window.cancelAnimationFrame(id)},
   URL:class extends URL{
     static createObjectURL(obj){const u=URL.createObjectURL(obj);urls.add(u);return u}
     static revokeObjectURL(u){urls.delete(u);URL.revokeObjectURL(u)}
   },
   Worker:class extends Worker{constructor(...a){super(...a);own(()=>this.terminate())}}
 })
 if(window.AudioContext){
   scope.AudioContext=scope.webkitAudioContext=class extends AudioContext{
     constructor(...a){super(...a);own(()=>{if(this.state!=='closed')this.close().catch(()=>{})})}
   }
 }
 return {
   watch(gl){if(gl)own(()=>gl.getExtension('WEBGL_lose_context')?.loseContext());return gl},
   gpu(r){own(()=>{try{r.dispose()}finally{r.forceContextLoss()}});return r},
   close(){
     if(closed)return
     closed=true
     for(const t of timers)window.clearTimeout(t)
     for(const f of frames)window.cancelAnimationFrame(f)
     for(const release of clean.reverse())try{release()}catch(e){console.warn(e)}
     for(const u of urls)URL.revokeObjectURL(u)
   }
 }
}
