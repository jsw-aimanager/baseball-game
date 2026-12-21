// Visual detailing on H29's original room. No edits to its simulation.
export function roomDetail(T,group,turf,faces){
 const mat=turf.material
 const grain=mat.map
 const pile=mat.roughnessMap
 grain.anisotropy=pile.anisotropy=4
 mat.bumpMap=pile;mat.bumpScale=.0011
 const previous=mat.onBeforeCompile
 mat.onBeforeCompile=function(sh,...args){
   previous.call(this,sh,...args)
   sh.fragmentShader=sh.fragmentShader.replace('#include <roughnessmap_fragment>',`
    #include <roughnessmap_fragment>
    float lateral=abs(roomG.x);
    float margin=max(0.,3.50-lateral);
    float base=exp(-margin*7.);
    float fibre=texture2D(map,vMapUv*vec2(1.79,1.39)).g;
    float lane=exp(-pow(abs(lateral-.36)*3.6,2.));
    float wear=lane*(.32+.25*sin(roomG.z*1.32)+.15*sin(roomG.z*3.13));
    float lay=sin(roomG.x*4.8+fibre*.29+.037*sin(roomG.z));
    vec3 straw=vec3(.18,.25,.087);
    diffuseColor.rgb=mix(diffuseColor.rgb,straw,.13+.15*wear)
      *(.97+.05*lay+.41*(fibre-.20))*(1.-base*.55);
    roughnessFactor=clamp(roughnessFactor-.16*wear+.024*lay,.56,1.);
   `)
 }
 mat.customProgramCacheKey=()=>'campus-pile-1'
 const hem=new T.MeshStandardMaterial({color:0x1e2522,roughness:.82})
 for(const [name,list] of Object.entries(faces)){
   if(name==='roof')continue
   for(const mesh of [...list]){
     const {width:w,height:h,depth:d}=mesh.geometry.parameters
     if(mesh.geometry.type==='BoxGeometry'){
       if(h===.9||h===.92){
         // Recess cushion joins into the existing padded face.
         const count=Math.round(mesh.material.map.repeat.x),axis=w>d?'x':'z'
         const geometry=new T.BoxGeometry(w,h,d,axis==='x'?count*12:1,10,axis==='z'?count*12:1)
         const p=geometry.attributes.position
         for(let i=0;i<p.count;i++){
           const u=(axis==='x'?p.getX(i)/w:p.getZ(i)/d)+.5
           const a=Math.pow(Math.abs(Math.cos(Math.PI*u*count)),32)
           const v=Math.pow(2*p.getY(i)/h,8)
           const k=1-.30*a-.31*v
           if(axis==='x')p.setZ(i,p.getZ(i)*k)
           else p.setX(i,p.getX(i)*k)
         }
         geometry.computeVertexNormals();mesh.geometry.dispose();mesh.geometry=geometry
         mesh.material.roughness=.71;mesh.material.map.anisotropy=4
       }
       continue
     }
     if(mesh.geometry.type!=='PlaneGeometry'||!mesh.material.transparent)continue
     const geo=new T.PlaneGeometry(w,h,Math.ceil(w*12),40)
     const p=geo.attributes.position
     const direction=(name==='right'||name==='home')?1:-1
     for(let i=0;i<p.count;i++){
       const u=p.getX(i),v=p.getY(i)+h/2
       const bay=Math.sin((u+w/2)*Math.PI/2.5)**2
       const span=Math.max(0,Math.sin(Math.PI*(v-.93)/(h-.93)))
       // Relaxation into the space behind the plane. Remain flush with the lower pads.
       const sag=span*(.008+.024*bay+.006*Math.sin(10*u+v)+.002*Math.sin(19*u-2*v))
       p.setZ(i,direction*sag)
       p.setY(i,v-h/2-.052*span*bay)
     }
     geo.computeVertexNormals();mesh.geometry.dispose();mesh.geometry=geo
     mesh.material.map.anisotropy=4
     // Tie cords are visible against the backing. Keep H29's cutaway groups.
     for(const y of [.936,h-.014]){
       const points=Array.from({length:Math.ceil(w*6)+1},(_,i)=>{
         const x=i*w/Math.ceil(w*6)
         return new T.Vector3(x-w/2,y-h/2-.025*Math.sin(x*Math.PI/2.5)**2,0)
       })
       const strip=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(points),points.length,.008,5),hem)
       strip.position.copy(mesh.position);strip.rotation.copy(mesh.rotation)
       group.add(strip);list.push(strip)
     }
   }
 }
}
