// Build solely from the SHA-checked H29 snapshot in runtime.js.
export function studio(T){
 const make=new Function('T',`
 const renderer={capabilities:{getMaxAnisotropy:()=>8}},targetDistance=19.3,HOME_APEX_Z=-.8596
 const scene6=new T.Group(),pen={},signal5={},ball={},sim=0,slot25=()=>new T.Vector3(),buildZone6=()=>{},apply27=()=>{}
 ${"function fieldTexture(width, height, paint) {\n  const canvas = document.createElement('canvas');\n  canvas.width = width;\n  canvas.height = height;\n  paint(canvas.getContext('2d'), width, height);\n  const texture = new T.CanvasTexture(canvas);\n  texture.colorSpace = T.SRGBColorSpace;\n  texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());\n  return texture;\n}\n"}
 ${"function repeatableFieldRandom() {\n  let seed = 707;\n  return () => {\n    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;\n    return seed / 4294967296;\n  };\n}\n\n"}
 ${"function mound(x,z){\n const u=z+targetDistance, r=Math.hypot(x,u-.4572);\n return Math.max(.1016,Math.min(.254,.254-(u-.1524)/12))*Math.max(0,Math.min(1,(2.7432-r)/1.2192));\n}\n"}
 ${"function cage(){\n if(pen.lane){scene6.remove(pen.lane);pen.lane.traverse(o=>{o.geometry?.dispose();o.material?.map?.dispose();o.material?.dispose()})}\n const group=pen.lane=new T.Group();scene6.add(group);\n const d=targetDistance,mid=(3-d-3)/2,length=d+6, width=7,home=HOME_APEX_Z;\n const lampG=fieldTexture(64,256,(c,w,h)=>{c.fillStyle='#151c1b';c.fillRect(0,0,w,h);c.fillStyle='#575e58';c.fillRect(4,6,56,244);const q=c.createLinearGradient(0,0,64,0);q.addColorStop(0,'#8d938a');q.addColorStop(.15,'#e8e6d6');q.addColorStop(.5,'#fffbe9');q.addColorStop(.85,'#e8e6d6');q.addColorStop(1,'#8d938a');c.fillStyle=q;c.fillRect(9,12,46,232);for(let y=18;y<244;y+=9){c.fillStyle='#756f5b22';c.fillRect(9,y,46,1)}});\n const padG=fieldTexture(128,256,(c,w,h)=>{c.fillStyle='#78252c';c.fillRect(0,0,w,h);const q=c.createLinearGradient(0,0,w,0);q.addColorStop(0,'#260f138f');q.addColorStop(.04,'#b8694b34');q.addColorStop(.12,'#00000000');q.addColorStop(.90,'#00000000');q.addColorStop(.98,'#2b11187a');q.addColorStop(1,'#130b10af');c.fillStyle=q;c.fillRect(0,0,w,h);const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#f2b18b15');g.addColorStop(.4,'#00000000');g.addColorStop(1,'#120b1575');c.fillStyle=g;c.fillRect(0,0,w,h);c.strokeStyle='#a8634f28';c.lineWidth=1;for(let x=0;x<7;x++){c.beginPath();c.moveTo(20+x*14,211);c.quadraticCurveTo(25+x*12,222,32+x*10,232);c.stroke()}for(const y of [6,248]){\n   c.fillStyle='#260e1799';c.fillRect(0,y,128,2);c.fillStyle='#ffd19d55';c.fillRect(0,y+2,128,1);\n   for(let x=8;x<128;x+=8)c.fillRect(x,y+4,4,1)\n  }\n  for(const y of [20,234])for(const x of [10,118]){\n   for(const [r,col] of [[4,'#3a1921'],[2.8,'#ac9480'],[1.6,'#261821']]){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fill()}\n  }\n });padG.wrapS=T.RepeatWrapping;padG.repeat.set(length/1.20,1);\n\n // Capture only enclosing surfaces. Turf, chalk, mound, lights and plates stay in the world.\n const faces=group.userData.cut25={left:[],right:[],home:[],mound:[],roof:[]};\n let face=null;\n function slab(x,y,z,w,h,l,color,lit=false){\n  const g=new T.BoxGeometry(w,h,l),material=lit?new T.MeshStandardMaterial({map:lampG,emissive:0xffffff,emissiveMap:lampG,emissiveIntensity:1.6,roughness:.42,metalness:.12}):new T.MeshStandardMaterial({color,roughness:.93});\n  if(lit){const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)if(Math.floor(i/4)!==3)uv.setXY(i,.01,.01);uv.needsUpdate=true;}\n  const m=new T.Mesh(g,material);m.position.set(x,y,z);m.receiveShadow=true;group.add(m);if(face)faces[lit?\"roof\":face].push(m);return m\n }\n const turf=slab(0,-.05,mid,8,.1,length+1,0xffffff);\n // Short-pile turf: laid fibres, infill and local use-wear, not repeating lawn stripes.\n const tex=fieldTexture(512,512,(c,w,h)=>{\n  const rnd=repeatableFieldRandom();c.fillStyle='#267c37';c.fillRect(0,0,w,h);\n  for(let j=0;j<12;j++){const x=rnd()*w,y=rnd()*h,g=c.createRadialGradient(x,y,0,x,y,140);g.addColorStop(0,j%2?'#143b2312':'#bad67d10');g.addColorStop(1,'#00000000');c.fillStyle=g;c.fillRect(0,0,w,h)}\n  for(let i=0;i<54000;i++){const x=rnd()*w,y=rnd()*h,k=rnd();c.strokeStyle=k<.36?'#113e2690':k<.72?'#61a84570':'#a7bf6970';c.lineWidth=.65;c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+.65,y-1.2,x+.25+rnd()*.9,y-1.2-rnd()*2.0);c.stroke()}\n });\n tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(3,length/2.66);turf.material.map=tex;\n const pile=fieldTexture(512,512,(c,w,h)=>{const rnd=repeatableFieldRandom();c.fillStyle='#80ed80';c.fillRect(0,0,w,h);for(let i=0;i<34000;i++){const k=rnd();c.strokeStyle=k<.5?'#50e050':'#b8f8b8';c.lineWidth=.7;c.beginPath();const x=rnd()*w,y=rnd()*h;c.moveTo(x,y);c.lineTo(x+.4,y-2-rnd()*1.2);c.stroke()}});pile.colorSpace=T.NoColorSpace;pile.wrapS=pile.wrapT=T.RepeatWrapping;pile.repeat.copy(tex.repeat);turf.material.roughnessMap=pile;turf.material.roughness=1;\n turf.material.onBeforeCompile=sh=>{\n  sh.vertexShader='varying vec3 roomG;\\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nroomG=(modelMatrix*vec4(position,1.)).xyz;');\n  sh.fragmentShader='varying vec3 roomG;\\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>\n   float wallG=.44+.56*smoothstep(0.,.48,3.50-abs(roomG.x));\n   vec2 homeG=vec2((abs(roomG.x)-.33)/.24,(roomG.z+.33)/.53);\n   float wearG=exp(-dot(homeG,homeG)*1.7);\n   float rimG=1.-smoothstep(.035,.20,abs(length(roomG.xz-vec2(0.,${-d+.4572}))-2.70));\n   diffuseColor.rgb*=wallG*(1.-.15*wearG);\n   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.115,.061,.028),.14*rimG);\n  `);\n };\n const wallG=fieldTexture(512,512,(c,w,h)=>{c.fillStyle='#82938b';c.fillRect(0,0,w,h);const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#ffffff10');g.addColorStop(.65,'#00000000');g.addColorStop(1,'#111e1c68');c.fillStyle=g;c.fillRect(0,0,w,h);for(let x=0;x<w;x+=128){c.fillStyle='#15292238';c.fillRect(x,0,2,h);c.fillStyle='#bdc8ba30';c.fillRect(x+2,0,1,h)}for(let j=0;j<7;j++){c.strokeStyle='#44594e16';c.lineWidth=2;c.beginPath();c.moveTo(20+j*67,360);c.quadraticCurveTo(26+j*67,375,42+j*67,379);c.stroke()}});wallG.wrapS=wallG.wrapT=T.RepeatWrapping;wallG.repeat.set(length/3,1);\n const net=fieldTexture(64,64,c=>{c.clearRect(0,0,64,64);c.fillStyle='#050b10';c.fillRect(0,0,3,64);c.fillRect(0,0,64,3);c.fillRect(0,0,5,5);c.fillStyle='#51647888';c.fillRect(0,0,1,64);c.fillRect(0,0,64,1)});\n function screen(x,y,z,w,h,rot,tilt=0){\n  const map=net.clone();map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(w/.072,h/.072);map.needsUpdate=true;\n  const mesh=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,side:T.DoubleSide}));\n  mesh.position.set(x,y,z);mesh.rotation.set(tilt,rot,0);group.add(mesh);faces[face].push(mesh)\n }\n for(const sign of [-1,1]){\n  face=sign<0?'left':'right';const sideWallG=slab(sign*3.86,3,mid,.08,6,length+.2,0xffffff);sideWallG.material.map=wallG;\n  const padWallG=slab(sign*3.54,.45,mid,.075,.9,length,0xffffff);padWallG.material.map=padG;padWallG.material.roughness=.89;\n  screen(sign*3.5,2.75,mid,length,5.5,Math.PI/2);\n  const wallFace=face;face=null;slab(sign*1.53,.003,mid,.027,.004,length,0xf4f0de);face=wallFace;\n  for(let z=2.8;z>-d-3;z-=2.5){\n   slab(sign*3.58,2.8,z,.1,5.6,.1,0x111b23);\n   slab(sign*1.76,5.65,z,.22,.05,1.8,0xf3faff,true)\n  }\n }\n for(const z of [3,-d-3]){face=z>0?'home':'mound';\n  slab(0,3,z+(z>0?.15:-.15),8,6,.12,0x222d34);\n  screen(0,2.75,z,7,5.5,0);\n  const endPad=slab(0,.46,z+(z>0?.06:-.06),7,.92,.08,0xffffff);\n  const wrap=padG.clone();wrap.repeat.x=6;wrap.needsUpdate=true;\n  endPad.material.map=wrap;endPad.material.roughness=.84\n }\n face='roof';const roofG=slab(0,5.95,mid,8,.1,length+.5,0x747a72);roofG.material.emissive.setHex(0x181d16);roofG.material.emissiveIntensity=.65;roofG.material.roughness=.82;screen(0,5.5,mid,7,length,0,Math.PI/2);\n for(let z=3;z>-d-3;z-=2.5){const beamG=slab(0,5.77,z,7.65,.1,.11,0x46524f);beamG.material.metalness=.25;beamG.material.roughness=.65;}\n face=null;\n const geom=new T.PlaneGeometry(5.4864,5.4864,144,144);geom.rotateX(-Math.PI/2);\n const v=geom.attributes.position;\n for(let i=0;i<v.count;i++)v.setY(i,mound(v.getX(i),v.getZ(i)-d+.4572)||-.006);\n geom.computeVertexNormals();\n // Baked clay wear and rim shading. Same terrain, lights and draw count.\n const clay17=fieldTexture(512,512,(c,w,h)=>{\n  const rnd=repeatableFieldRandom(),g=c.createRadialGradient(256,292,12,256,256,285);g.addColorStop(0,'#ad6041');g.addColorStop(.72,'#9c482f');g.addColorStop(1,'#703a2b');c.fillStyle=g;c.fillRect(0,0,w,h);\n  // Compacted rubber pivot and lead-foot landing connect by a dragged, worn lane.\n  c.save();c.translate(260,276);c.rotate(-.045);let z=c.createLinearGradient(0,-82,0,86);z.addColorStop(0,'#79452f00');z.addColorStop(.18,'#b27b5546');z.addColorStop(.86,'#7d492c4a');z.addColorStop(1,'#79452f00');c.fillStyle=z;c.fillRect(-19,-82,38,168);c.restore();\n  for(const [x,y,rx,ry,a] of [[247,215,21,12,.02],[266,352,28,19,-.13]]){c.save();c.translate(x,y);c.rotate(a);let g=c.createRadialGradient(0,0,1,0,0,rx*1.4);g.addColorStop(0,'#6d4934b0');g.addColorStop(.7,'#ab775278');g.addColorStop(1,'#9f604000');c.scale(1,ry/rx);c.fillStyle=g;c.fillRect(-rx*1.4,-rx*1.4,rx*2.8,rx*2.8);c.restore();for(let side of [-1,1])for(let k=0;k<5;k++){const px=x+side*(3.7+rnd()*.7),py=y+(k-2)*4.6+rnd()*.8;c.fillStyle='#49332248';c.beginPath();c.ellipse(px,py,.65+rnd()*.4,1.0+rnd()*.4,-.13,0,Math.PI*2);c.fill();c.fillStyle='#d59b6b28';c.fillRect(px+.5,py+.9,1.1,.55)}}\n  for(let i=0;i<23000;i++){const x=rnd()*w,y=rnd()*h,k=rnd();c.fillStyle=k<.45?'#4f342228':k<.8?'#dc9b6c34':'#e4b98536';c.beginPath();c.ellipse(x,y,.35+rnd()*1.1,.3+rnd()*.65,rnd()*3,0,Math.PI*2);c.fill()}\n  // Low-contrast rake arcs stop at the compacted lane, rather than uniform stripes.\n  for(let j=0;j<6;j++){c.strokeStyle=j%2?'#d595601a':'#57342316';c.lineWidth=.55;c.beginPath();c.ellipse(260,330,76+j*4.5,49+j*2.8,.1,.25+j*.18,.62+j*.18);c.stroke()}\n });clay17.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());\n const claySurfaceG=fieldTexture(512,512,(c,w,h)=>{const rnd=repeatableFieldRandom();c.fillStyle='#80f280';c.fillRect(0,0,w,h);for(let i=0;i<19000;i++){const a=Math.floor(80+rnd()*105);c.fillStyle='rgb('+a+',242,'+a+')';c.fillRect(rnd()*w,rnd()*h,1.4,1.0)}for(const [x,y] of [[247,215],[266,352]]){const g=c.createRadialGradient(x,y,0,x,y,32);g.addColorStop(0,'#6ae26a');g.addColorStop(1,'#80f28000');c.fillStyle=g;c.fillRect(x-34,y-34,68,68)}});claySurfaceG.colorSpace=T.NoColorSpace;\n const mat=new T.Mesh(geom,new T.MeshStandardMaterial({map:clay17,bumpMap:claySurfaceG,bumpScale:.002,roughnessMap:claySurfaceG,roughness:1}));mat.receiveShadow=true;mat.position.z=-d+.4572;group.add(mat);\n slab(0,.256,-d-.0762,.6096,.004,.1524,0xfbf7ed);\n const plate=new T.Shape();plate.moveTo(0,0);plate.lineTo(.2159,.2159);plate.lineTo(.2159,.4318);plate.lineTo(-.2159,.4318);plate.lineTo(-.2159,.2159);plate.closePath();\n const hp=new T.Mesh(new T.ShapeGeometry(plate),new T.MeshStandardMaterial({color:0xffffff,map:fieldTexture(256,256,(c,w,h)=>{c.fillStyle='#e4dfce';c.fillRect(0,0,w,h);const g=c.createRadialGradient(128,128,60,128,128,175);g.addColorStop(0,'#b09b7e00');g.addColorStop(1,'#79634b88');c.fillStyle=g;c.fillRect(0,0,w,h);c.strokeStyle='#83745c38';c.lineWidth=3;for(let i=0;i<7;i++){c.beginPath();c.moveTo(22+i*11,194-i*4);c.lineTo(94+i*11,184-i*4);c.stroke()}}),roughness:.91}));hp.rotation.x=-Math.PI/2;hp.position.set(0,.004,home);group.add(hp);buildZone6(group);\n for(let i=0;i<2;i++){const light=new T.PointLight(0xfff6e9,68,19);light.position.set(i?1.15:-1.15,4.45,i?-d+2.5:-2.1);group.add(light)}\n apply27();\n}\n\n\n\n".replace('group.add(hp);','group.add(hp);group.userData.art={hp,mat,turf,padG,wallG,lampG};')}
 cage()
 return {lane:pen.lane}
 `)(T)
 const {hp,mat,turf,padG,wallG,lampG}=make.lane.userData.art
 const loader=new T.TextureLoader()
 const [park,sod]=['sky.jpg','grass.jpg'].map(file=>{const t=loader.load(new URL(file,import.meta.url).href);t.colorSpace=T.SRGBColorSpace;return t})
 return {lane:make.lane,park,sod,hp,mat,turf,padG,wallG,lampG}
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

