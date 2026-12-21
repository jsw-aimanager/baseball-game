// Build solely from the SHA-checked H29 snapshot in runtime.js.
export function studio(T,html){
 const part=(a,b)=>{const i=html.indexOf(a),j=html.indexOf(b,i);if(i<0||j<0)throw Error(a);return html.slice(i,j)}
 const make=new Function('T',`
 const renderer={capabilities:{getMaxAnisotropy:()=>8}},targetDistance=19.3,HOME_APEX_Z=-.8596
 const scene6=new T.Group(),pen={},signal5={},ball={},sim=0,slot25=()=>new T.Vector3(),buildZone6=()=>{},apply27=()=>{}
 ${part('function fieldTexture(', 'function fieldSurface(')}
 ${part('function repeatableFieldRandom()', '// Park environment')}
 ${part('function mound(x,z)', 'const tone27')}
 ${part('function cage(){','// P8. Independent').replace('group.add(hp);','group.add(hp);group.userData.art={hp,mat,turf,padG,wallG,lampG};')}
 ${part('function createPitcher9(', 'const player=makeRig(')}
 cage()
 return {lane:pen.lane,make:createPitcher9}
 `)(T)
 const {hp,mat,turf,padG,wallG,lampG}=make.lane.userData.art
 const donor=make.make(true)
 const images=part('const park=photo(', 'const skyDome=').match(/data:image\/jpeg;base64,[^']+/g)
 const loader=new T.TextureLoader()
 const [park,sod]=images.map(url=>{const t=loader.load(url);t.colorSpace=T.SRGBColorSpace;return t})
 const leather=new Function('T',part('function fieldTexture(', 'function fieldSurface(')+part('function repeatableFieldRandom()', '// Park environment')+'const rand=repeatableFieldRandom(),renderer={capabilities:{getMaxAnisotropy:()=>8}};'+part('const grain=fieldTexture(256,256,','for(const h of Object.values(humanBodies)){')+'return leather')(T)
 function dress(human,first=false){
   const g=human.visualGlove
   g.traverse(o=>{if(o.isMesh&&o.material?.color){o.material=o.material.clone();o.material.color.multiplyScalar(.46);leather(o.material)}})

   const bones=Object.fromEntries(human.body.skeleton.bones.map(b=>[b.name,b]))
   // Keep the original hand skin, finger transforms, pocket and shoe contact geometry.
   for(const mesh of [human.body,human.arms].filter(Boolean)){
     const g=mesh.geometry,s=g.attributes.skinIndex,w=g.attributes.skinWeight
     const idx=g.index.array,out=[]
     function keep(i){
       let j=0
       for(let n=1;n<4;n++)if(w.getComponent(i,n)>w.getComponent(i,j))j=n
       return /Hand/.test(human.body.skeleton.bones[s.getComponent(i,j)].name)
     }
     for(let j=0;j<idx.length;j+=3)if(keep(idx[j])||keep(idx[j+1])||keep(idx[j+2]))out.push(idx[j],idx[j+1],idx[j+2])
     g.setIndex(out)
   }
   function wear(src,dst,offset=0,sy=1,end=null){
     const node=bones[dst],mount=new T.Group()
     node.add(mount)
     if(end){
       const axis=bones[end].position.clone()
       mount.scale.y=axis.length()/sy
       mount.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),axis.normalize())
     }else{
       mount.position.y=offset;mount.scale.set(1,sy,-1)
     }
     for(const m of donor.bones[src].children)if(m.isMesh){
       const c=m.clone()
       if(first&&!end&&!src.endsWith("Foot"))c.layers.set(1)
       mount.add(c)
     }
     return mount
   }
   wear('Hips','Hips',-.014);wear('Lumbar','Spine',-.03,1.25)
   wear('Thorax','Spine2',-.045,1.04);wear('Cervical','Neck',-.015)
   wear('Head','Head',.065)
   for(const side of ['Right','Left']){
     const limb=(a,b,size)=>wear(side+a,side+a,0,size,side+b)
     const shoe=wear(side+'Foot',side+'Foot',0)
     const toe=new T.Group();toe.position.set(0,-.043,.104);shoe.add(toe)
     for(const m of donor.bones[side+'Toe'].children)if(m.isMesh)toe.add(m.clone())
     limb('UpLeg','Leg',.438);limb('Leg','Foot',.438)
     limb('Arm','ForeArm',.319)
     const fore=limb('ForeArm','Hand',.282)
     const roll=new T.Group();roll.position.y=.11;fore.add(roll)
     for(const m of donor.bones[side+'Pronator'].children)if(m.isMesh)roll.add(m.clone())
     wear(side+'Scapula',side+'Shoulder',-.018)
     wear(side+'Clavicle',side+'Arm',0)
   }
 }
 const mitt=new Function('T','h',part('  const g=h.visualGlove;', '  g.userData.fold7(.91,0);')+'g.userData.fold7(.18,0);')
 function receiver(h,waiting){
   const head=h.body.skeleton.getBoneByName('Head')
   for(const m of [...head.children])if(m.isMesh)head.remove(m)
   const face=new T.Group()
   face.scale.z=-1;face.position.y=.065;head.add(face)
   for(const m of donor.bones.Head.children)if(m.isMesh)face.add(m.clone())
   // Curved guard rails around the face. Spectator layer only in first person.
   const guard=new T.MeshStandardMaterial({color:0x202d3a,roughness:.44,metalness:.65})
   for(const y of [-.089,-.056,-.024,.035]){
     const pts=[-.105,-.06,0,.06,.105].map(x=>new T.Vector3(x,y,.15-7*x*x))
     face.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),14,.005,6),guard))
   }
   for(const x of [-.074,-.02,.02,.074]){
     const post=new T.Mesh(new T.CylinderGeometry(.004,.004,.137,8),guard)
     post.position.set(x,-.029,.15-7*x*x);face.add(post)
   }
   const sk=h.body.skeleton
   const navy=new T.MeshStandardMaterial({color:0x101e30,roughness:.61})
   const silver=new T.MeshStandardMaterial({color:0xaaadac,metalness:.55})
   function mount(bone,mesh,x,y,z){
     mesh.position.set(x,y,z)
     if(!waiting)mesh.layers.set(1)
     sk.getBoneByName(bone).add(mesh)
   }
   for(const s of ['Left','Right']){
     const side=s==='Left'?1:-1
     for(const y of [-.10,-.27]){
       mount(s+'Leg',new T.Mesh(new T.CylinderGeometry(.084,.083,.025,16),navy),0,y,0)
       mount(s+'Leg',new T.Mesh(new T.BoxGeometry(.018,.022,.034),silver),side*.083,y,0)
     }
     const shell=new T.Mesh(new T.SphereGeometry(1,20,14),navy)
     shell.scale.set(.081,.164,.035);mount(s+'Leg',shell,0,-.192,-.078)
     for(const y of [-.13,-.17,-.21,-.25]){
       const rib=new T.Mesh(new T.CapsuleGeometry(.006,.09,4,8),guard)
       rib.rotation.z=Math.PI/2;mount(s+'Leg',rib,0,y,-.111)
     }
     for(const m of donor.bones[s+'Foot'].children)if(m.isMesh){
       const boot=m.clone();boot.scale.z*=-1
       mount(s+'Foot',boot,boot.position.x,boot.position.y,-boot.position.z)
     }
   }
   if(!waiting)face.traverse(o=>o.layers.set(1))
   else mitt(T,h)
 }
 function cover(ball){
   const pts=JSON.parse(part('window.OLB3Red=', ';').slice(15))
   const c=document.createElement('canvas');c.width=512;c.height=256
   const ctx=c.getContext('2d');ctx.fillStyle='#f3ede2';ctx.fillRect(0,0,512,256)
   ctx.fillStyle='#a2262a'
   for(const [x,y,z] of pts){
     const u=512*((1+Math.atan2(z,-x)/(2*Math.PI))%1),v=256*Math.acos(T.MathUtils.clamp(y,-1,1))/Math.PI
     ctx.fillRect(u-1,v-1,2,2)
   }
   const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace
   ball.material.map=tex;ball.material.needsUpdate=true
 }
 return {lane:make.lane,park,sod,dress,receiver,cover,hp,mat,turf,padG,wallG,lampG}
}
export function finish(T,map,art,sites,active){
 const {park,sod,mat,hp,turf,padG,lampG,wallG}=art
 const sky=new T.Mesh(new T.SphereGeometry(306,64,32),new T.MeshBasicMaterial({map:park,side:T.BackSide,depthWrite:false,fog:false}))
 sky.scale.set(1,.78,1);sky.rotation.y=-1.05;sky.renderOrder=-100;map.add(sky)
 const repeat=(src,x,y)=>{const t=src.clone();t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(x,y);t.anisotropy=8;t.needsUpdate=true;return t}
 // Texture in metres instead of stretching a whole field over one UV tile.
 const noise=document.createElement('canvas');noise.width=noise.height=256
 const ctx=noise.getContext('2d'),data=ctx.createImageData(256,256)
 let n=871
 for(let i=0;i<data.data.length;i+=4){
   n=(Math.imul(n,1664525)+1013904223)>>>0
   const k=125+((n^(n>>>11)^(n>>>19))&255)*.50
   data.data.set([k,k,k,255],i)
 }
 ctx.putImageData(data,0,0)
 const grain=new T.CanvasTexture(noise)
 for(const o of map.children){
   if(!o.isInstancedMesh)continue
   const m=o.material,c=m.color.getHex()
   if(c===0x73958d){o.visible=false;continue}
   if(c===0x558343||c===0x7ca246||c===0xf5cbd2){
     const tree=new T.IcosahedronGeometry(1,3),p=tree.attributes.position
     for(let j=0;j<p.count;j++){
       const a=new T.Vector3().fromBufferAttribute(p,j)
       a.multiplyScalar(.94+.11*Math.sin(12*a.x+3*a.z)*Math.cos(13*a.y-5*a.x)+.05*Math.sin(91*a.z))
       p.setXYZ(j,a.x,a.y,a.z)
     }
     tree.computeVertexNormals();o.geometry=tree
   }
   const id=o.userData.surface,grass=id==="turf"&&c!==0x73a25b&&c!==0x398654,field=id==="turf"&&!grass
   const dirt=id==="clay"||id==="track"
   const wall=c===0x546574||c===0xdee4e2
   const surface=grass?turf.material.map:field?sod:dirt||!wall?grain:wallG
   const f=grass?.37:field?.23:dirt?1.22:wall?.22:.68
   if(grass)m.color.setHex(c===0x459466?0xb3c2ac:0xc9d5bb)
   if(field)m.color.setHex(0xc9eeab)
   if(wall)m.color.multiplyScalar(1.45)
   if(dirt)m.color.multiplyScalar(.88)
   m.map=repeat(surface,f,f);m.roughness=wall?.53:.93
   m.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <uv_vertex>',`
     #include <uv_vertex>
     vec3 loc=(instanceMatrix*vec4(position,1.)).xyz;
     vec2 planar=abs(normal.y)>.5?loc.xz:abs(normal.x)>.5?loc.zy:loc.xy;
     vMapUv=(mapTransform*vec3(planar,1.)).xy;
   `)}
 }
 function bar(x,y,z,w,h,d,material){
   const obj=new T.Mesh(new T.BoxGeometry(w,h,d),material)
   if(material===pad)obj.userData.surface="pad";obj.position.set(x,y,z);obj.receiveShadow=true;map.add(obj);return obj
 }
 const pad=new T.MeshStandardMaterial({map:repeat(padG,4,1),roughness:.78})
 const glow=new T.MeshStandardMaterial({map:lampG,emissiveMap:lampG,emissive:0xffffff,emissiveIntensity:2})
 for(const s of sites.filter(s=>s.kind==='pitch')){
   if(s.nativeRoom)continue
   if(s!==active){
     const m=mat.clone();m.rotation.y=Math.PI;m.position.set(s.x,0,s.z-.4572);map.add(m)
     bar(s.x,.256,s.z+.0762,.6096,.004,.1524,new T.MeshStandardMaterial({color:0xfbf7ed}))
   }
   const plate=hp.clone();plate.rotation.z=Math.PI;plate.position.set(s.x,.052,s.z-18.4404);map.add(plate)
   bar(s.x,.45,s.z<-40?-65.4:-31.92,4.96,.90,.056,pad)
 }
 for(const x of [19])for(let i=0;i<5;i++){
   const o=bar(x,.45,-44.8-i*4.6,4.58,.90,.067,pad);o.rotation.y=Math.PI/2
 }
 for(let z=-44;z>-67;z-=5)for(const x of [-8,1,10,19]){
   bar(x,6.22,z,3.96,.055,.46,glow)
 }
 // Walking uses the same authored cage. Only the three surfaces across
 // the entrance (net, pad, wall) have a 2 x 3 m opening until F closes it.
 const site=sites.find(s=>s.nativeRoom)
 const room=new T.Group()
 room.rotation.y=Math.PI;room.position.set(site.x,0,site.z-site.len)
 map.add(room)
 for(const item of art.lane.children){
   if(!art.lane.userData.cut25.mound.includes(item)){
     room.add(item.clone());continue
   }
   const {width:w,height:h}=item.geometry.parameters
   const section=(x,y,width,height)=>{
     const panel=item.clone()
     panel.scale.set(width/w,height/h,1)
     panel.position.set(x,y,item.position.z)
     if(item.material.map){
       panel.material=item.material.clone()
       const tex=panel.material.map=item.material.map.clone()
       tex.offset.set((x-width/2+w/2)/w*tex.repeat.x,(y-height/2)/h*tex.repeat.y)
       tex.repeat.set(tex.repeat.x*width/w,tex.repeat.y*height/h)
     }
     room.add(panel)
   }
   for(const side of [-1,1])section(side*(w+2)/4,h/2,(w-2)/2,h)
   if(h>3)section(0,(h+3)/2,2,h-3)
 }
 return sky
}

