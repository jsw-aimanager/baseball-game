import {floorAt,surfaces} from './surface.mjs'
// Render-only snapshots of the Q/H29 campus poses, in metres. No training skeleton.
export async function players(T,scene,sites,layers){
 const res=await fetch(new URL('players.bin',import.meta.url))
 if(!res.ok)throw Error('선수 모델 '+res.status)
 const [models,grip,images]=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).json()
 const textures={}
 for(const [key,uri] of Object.entries(images)){
   const map=await new T.TextureLoader().loadAsync(uri)
   map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;textures[key]=map
 }
 const groups=models.map(model=>{
   const group=new T.Group()
   for(const [key,[pts,normals,indices,uv,colors]] of Object.entries(model)){
     if(!indices.length)continue
     const [hex,rough,slot]=key.split(',');const color=Number(hex),r=Number(rough)
     const g=new T.BufferGeometry()
     g.setAttribute('position',new T.Float32BufferAttribute(pts.map(x=>x/10000),3))
     g.setAttribute('normal',new T.Int8BufferAttribute(normals,3,true))
     if(uv.length)g.setAttribute('uv',new T.Float32BufferAttribute(uv.map(x=>x/8192),2))
     const tint=colors.length===pts.length
     if(tint)g.setAttribute('color',new T.Float32BufferAttribute(colors.map(x=>x/1024),3))
     g.setIndex(indices)
     const mesh=new T.Mesh(g,new T.MeshStandardMaterial({color,vertexColors:tint,map:textures[slot]||null,roughness:r/100,side:T.DoubleSide}))
     mesh.castShadow=mesh.receiveShadow=true
     group.add(mesh)
   }
   return group
 })
 // Sole extents from the two static stance meshes, in metres.
 const shade=document.createElement('canvas');shade.width=shade.height=64
 const ink=shade.getContext('2d'),fall=ink.createRadialGradient(32,32,0,32,32,32)
 fall.addColorStop(0,'rgba(0,0,0,.68)');fall.addColorStop(.5,'rgba(0,0,0,.38)');fall.addColorStop(1,'transparent')
 ink.fillStyle=fall;ink.fillRect(0,0,64,64)
 const sole=new T.Mesh(new T.PlaneGeometry(.30,.49),new T.MeshBasicMaterial({map:new T.CanvasTexture(shade),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1}))
 sole.rotation.x=-Math.PI/2
 const npcs=sites.map(s=>{
   const g=groups[+(s.kind==='pitch')].clone()
   g.position.set(s.x,0,s.z-s.len-.19)
   g.position.y=floorAt(layers,g.position.x,g.position.z)[5]
   for(const sign of [-1,1]){
     const foot=sole.clone()
     foot.position.set(sign*(s.kind==='pitch'?.271:.12),.002,.073)
     g.add(foot)
   }
   scene.add(g);return g
 })
 const body=groups[2],socket=new T.Object3D()
 socket.position.set(grip[0],grip[1]-.031,grip[2]-33)
 body.add(socket);scene.add(body)
 // Baked hands, ball and leather rotate around the same shoulder.
 const arms=[]
 for(const mesh of body.children.filter(m=>m.isMesh)){
  const geo=mesh.geometry,pos=geo.attributes.position,n=geo.attributes.normal
  const rest=pos.array.slice(),normal=n.array.slice(),weights=[]
  const equipment=mesh.material.color.getHex()===11908533
  for(let i=0;i<pos.count;i++){
   const x=Math.abs(pos.getX(i)),y=pos.getY(i),z=pos.getZ(i)
   weights.push(equipment?1:T.MathUtils.smoothstep(y,.97,1.06)*Math.max(T.MathUtils.smoothstep(x,.16,.24),T.MathUtils.smoothstep(-z,.13,.23)))
  }
  arms.push({pos,n,rest,normal,weights,mesh})
  mesh.frustumCulled=false
 }
 const hold=socket.position.clone(),pivot=1.365
 let phase=0,pace=0,ready=0,stamp=0,lastYaw=0,turn=0,travel=0
 function carry(p,distance,left){
  const now=performance.now(),dt=Math.min(.12,(now-stamp)/1000);stamp=now
  const blend=1-Math.exp(-dt*10)
  const speed=distance<1.5?Math.min(8,distance/Math.max(.001,dt)):0
  pace+=(speed-pace)*blend;ready+=(Number(!!p.ready)-ready)*blend
  const forward=(p.x-px)*Math.sin(-p.yaw)-(p.z-pz)*Math.cos(p.yaw)
  if(Number.isFinite(forward)&&distance>.0001&&distance<1.5)travel+=(forward/distance-travel)*blend
  turn+=(T.MathUtils.clamp(p.yaw-lastYaw,-.16,.16)-turn)*blend;lastYaw=p.yaw
  if(speed)phase+=distance*Math.PI/(.75+.025*pace)
  const swing=(.16+.032*pace)*Math.min(1,pace/3)*Math.sin(phase)*(.48+.52*Math.abs(travel))
  const angle=s=>(1-ready)*(-1.05+.026*pace+s*(swing+turn)*(left?-1:1))
  for(const {pos,n,rest,normal,weights} of arms){
   for(let i=0;i<weights.length;i++){
    if(!weights[i])continue
    const k=i*3,a=angle(Math.sign(rest[k]))*weights[i],c=Math.cos(a),s=Math.sin(a),y=rest[k+1]-pivot,z=rest[k+2]
    pos.setY(i,pivot+c*y-s*z);pos.setZ(i,s*y+c*z)
    n.array[k+1]=Math.max(-127,Math.min(127,Math.round(c*normal[k+1]-s*normal[k+2])));n.array[k+2]=Math.max(-127,Math.min(127,Math.round(s*normal[k+1]+c*normal[k+2])))
   }
   pos.needsUpdate=n.needsUpdate=true
  }
  socket.position.copy(hold);socket.position.y-=pivot
  socket.position.applyAxisAngle(new T.Vector3(1,0,0),angle(1));socket.position.y+=pivot
 }
 let ctx,clip,pending,volume=.6**1.42,px,pz,walk=0
 const step=async()=>{
   if(!ctx||ctx.state!=='running')return
   if(!clip){
     const audio=ctx
     if(pending===audio)return
     pending=audio
     try{
     const response=await fetch(new URL('step.pcm',import.meta.url))
     if(audio!==ctx||!response.ok)return
     const samples=new Int16Array(await response.arrayBuffer())
     if(audio!==ctx)return
     clip=audio.createBuffer(1,samples.length,48000)
     clip.getChannelData(0).set(Float32Array.from(samples,v=>v/32768))
     }finally{if(pending===audio)pending=null}
   }
   const m=surfaces[floorAt(layers,px,pz)[4]],sound=ctx.createBufferSource(),gain=ctx.createGain()
   sound.buffer=clip;sound.playbackRate.value=m.step;gain.gain.value=volume*.4
   sound.connect(gain).connect(ctx.destination)
   if(px>-14&&px<24&&pz<-38&&pz>-69){
     const delay=ctx.createDelay(.1),echo=ctx.createGain()
     delay.delayTime.value=.032;echo.gain.value=.145;gain.connect(delay).connect(echo).connect(ctx.destination)
   }
   sound.start()
 }
 function pose(p,ball,left){
   for(const g of npcs)g.visible=Math.hypot(g.position.x-p.x,g.position.z-p.z)<42
   const distance=Math.hypot(px-p.x,pz-p.z)
   carry(p,distance,left);px=p.x;pz=p.z
   if(distance>0&&distance<1.5){
     walk+=distance
     if(walk>=.83){walk-=.83;step().catch(()=>{})}
   }
   body.rotation.y=p.yaw;body.scale.x=left?-1:1
   body.position.set(p.x,p.surface+.009*Math.min(1,pace/3)*Math.sin(phase*2),p.z)
   if(p.held)socket.getWorldPosition(ball.position)
 }
 pose.unlock=()=>{if(window.AudioContext){ctx??=new AudioContext();ctx.resume().catch(()=>{})}}
 pose.sleep=()=>{ctx?.close().catch(()=>{});ctx=clip=px=pz=undefined;walk=0}
 pose.settings=root=>{
   const control=id=>root.querySelector('#'+id)
   if(control('foleyVolume'))volume=control('foleyMute')?.checked||!control('foley-step')?.checked?0:(Number(control('foleyVolume').value)/100)**1.42
 }
 return pose
}
