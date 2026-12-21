// H29 receiving mitt. All changes precede the native bend7 calculation.
// Do not move the wrist, collision bowl, rim centreline or glove sockets.
export function fitBack(src){
 const sub=(from,to)=>{
   if(src.indexOf(from)<0)throw Error('H29 mitt profile')
   src=src.replace(from,to)
 }
 sub('pipe(ring(1.19,-.014),.006,rim,true);',`
  // Segmented edge binding sits inside the existing rim envelope.
  for(const [a,b] of [[-.91,.47],[.53,1.42],[1.49,3.95],[4.01,5.31]]){
    const edge=Array.from({length:19},(_,i)=>{
      const u=i/18,angle=a+(b-a)*u
      return pt(angle,1.143+.016*Math.sin(Math.PI*u),-.014)
    })
    pipe(edge,.0055,lace)
  }`)
 // The padded lip has a 26 mm swept radius. Recess the cord centre
 // 2 mm into that envelope. The collision path and seat are untouched.
 sub('pipe(ring(1,-.016),.026,hide,true);',`
  const edge6=pipe(ring(1,-.016),.026,hide,true)
  const binding=hide.clone();binding.color.setHex(0x34231e);binding.roughness=.62
  edge6.material=binding
  const cord6=new T.MeshStandardMaterial({color:0x966847,roughness:.71})
  const spine6=new T.CatmullRomCurve3(ring(1,-.016),true)
  for(let j=0;j<26;j++){
    if(j===4||j===6||j===15||j===19||j===21)continue
    const path=[]
    for(let k=0;k<=10;k++){
      const t=k/10, a=(j+.47+(j%2?1:-1)*.55*(t-.5))/26, angle=(t-.5)*3.0
      const centre=spine6.getPointAt(a),tangent=spine6.getTangentAt(a)
      const outward=new T.Vector3(-tangent.y,tangent.x,0).normalize()
      const normal=new T.Vector3().crossVectors(outward,tangent)
      path.push(centre.addScaledVector(outward,.024*Math.sin(angle)).addScaledVector(normal,.024*Math.cos(angle)))
    }
    pipe(path,.002,cord6)
  }`)
 sub('0x64584b','0x967154')
 // Cuff bases used to pierce the 37 mm palm seat. Keep the outward half,
 // taper the inner return to a 40 mm plane, clear of every seat vertex.
 sub('cuff.scale.set(.064,.060,.039);',`
  cuff.scale.set(.064,.060,.039);
  for(const pad of [cuff,gusset]){
    const p=pad.geometry.attributes.position
    const scale=(pad.position.z-.040)/pad.scale.z
    for(let i=0;i<p.count;i++)if(p.getZ(i)<0)p.setZ(i,p.getZ(i)*scale)
    pad.geometry.computeVertexNormals()
  }`)
 sub('const w=.054+.045*Math.sin(Math.PI*(.04+.92*t))**.84;',`
   const fan=Math.sin(Math.PI*(.04+.92*t))
   const w=(.051+.042*fan**.73)*(1+.045*u*t);`)
 sub('.0015*Math.cos(12*u+1.5*t)*Math.sin(t*Math.PI);',`
   .0015*Math.cos(12*u+1.5*t)*fan
   -fan*(.003+.008*(1-Math.pow(Math.abs(u),3))*
      Math.pow(.5+.5*Math.cos(4*Math.PI*(u+.085*t)),2));`)
 sub('panel7(profile,saddle);',`
   saddle.roughness=.52;hide.roughness=.48;rim.roughness=.42
   panel7(profile,saddle,24,44);`)
 sub('for(const u of [-.97,.97,-.53,.42])','for(const u of [-.97,.97,-.53,-.035,.46])')
 sub('const strap=(t,u)=>profile(.015+.195*t,u)', 'const strap=(t,u)=>profile(.018+(.165+.024*u)*t+.025*u*u,u)')
 // Compress the raised bolster into a welt at the heel, leave the swept rim intact.
 sub('pipe(arc(.78,.027),width,mat);pipe(arc(.78,.027+width),.0024,rim);',`
    const pad=pipe(arc(.78,.027),width,mat),p=pad.geometry.attributes.position
    for(let j=0;j<p.count;j++){
      const z=p.getZ(j)
      if(z>.027)p.setZ(j,.027+.65*(z-.027))
    }
    pad.geometry.computeVertexNormals()
    pipe(arc(.78,.027+.65*width),.0024,rim);`)
 return src
}

// Articulated leg protection in shin-local metres. The outer plates follow the
// existing lower-leg bone and never participate in hand or ball contacts.
export function guards(T,bone,mount,name,navy,trim,silver,side){
 for(const child of [...bone.children]){
   if(!child.isMesh||child.geometry.type!=='SphereGeometry')continue
   if(Math.abs(child.position.z+.019)<.0001||Math.abs(child.position.z+.053)<.0001)bone.remove(child)
 }
 const resin=new T.MeshStandardMaterial({color:0x213956,roughness:.43,metalness:.08,side:T.DoubleSide})
 function shell(rows,mat){
   const points=[],faces=[]
   for(const [j,[y,w,d,wrap]] of rows.entries()){
     for(let i=0;i<=16;i++){
       const u=i/8-1,t=u*1.34,k=points.length/3
       points.push(w*Math.sin(t),y-Math.max(0,y-.025)*.31*u*u,-d+wrap*(1-Math.cos(t))+.004*Math.abs(u)**.7)
       if(j&&i)faces.push(k-18,k-17,k,k-18,k,k-1)
     }
   }
   const geo=new T.BufferGeometry()
   geo.setAttribute('position',new T.Float32BufferAttribute(points,3));geo.setIndex(faces);geo.computeVertexNormals()
   const m=mat.clone();m.side=T.DoubleSide
   mount(name,new T.Mesh(geo,m),0,0,0)
 }
 // A fitted pad behind the joint bridges the flexion gap to the trousers.
 const liner=new T.Mesh(new T.SphereGeometry(1,20,12),navy)
 liner.scale.set(.081,.083,.085);mount(name,liner,0,.006,-.003)
 // Fabric lining wraps the joint behind two overlapping moulded plates.
 shell([[.105,.051,.024,.045],[.081,.071,.054,.074],[.04,.09,.1,.111],[-.04,.089,.099,.115],[-.12,.085,.096,.102],[-.24,.073,.093,.082],[-.33,.067,.08,.078]],navy)
 shell([[-.051,.084,.099,.101],[-.105,.086,.113,.104],[-.23,.072,.108,.092],[-.307,.061,.097,.079],[-.325,.048,.094,.072]],resin)
 shell([[.094,.047,.045,.05],[.078,.068,.084,.074],[.057,.08,.101,.101],[.014,.088,.121,.119],[-.033,.086,.119,.124],[-.071,.065,.109,.099],[-.078,.04,.108,.093]],resin)
 for(const y of [-.132,-.189,-.246]){
   const pts=[-1,-.6,0,.6,1].map(x=>new T.Vector3(.055*x,y-.013*(1-Math.abs(x)),-.114+.029*x*x-.04*(y+.16)))
   mount(name,new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),10,.003,6),trim),0,0,0)
 }
 for(const y of [.031,-.036])mount(name,new T.Mesh(new T.SphereGeometry(.005,8,6),silver),side*.081,y,-.059)
}
