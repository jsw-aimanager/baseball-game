// Original pattern in glove-local metres. The H29 seat remains the lining.
export function mittArt(T,g,bend,liner,pt){
 const tan=0xe1a660,dark=0x542918,welt=0x341f1c,thread=0xffdda1
 const V=(...a)=>new T.Vector3(...a), skin=[]
 for(const m of [...g.children])if(m.isMesh||m.isLine)g.remove(m)
 function add(geo,color){
  const p=geo.attributes.position,closed=geo.clone()
  for(let i=0;i<p.count;i++){
   const v=bend(V().fromBufferAttribute(p,i))
   closed.attributes.position.setXYZ(i,v.x,v.y,v.z)
  }
  closed.computeVertexNormals()
  for(const k of ['position','normal'])geo.morphAttributes[k]=[closed.attributes[k]]
  const m=new T.Mesh(geo,new T.MeshStandardMaterial({color,side:T.DoubleSide,roughness:.67}))
  m.castShadow=m.receiveShadow=true;m.frustumCulled=false
  g.add(m);skin.push(m)
 }
 const lining=liner.clone();lining.morphAttributes={};add(lining,dark)
 function patch(n,m,fn,col){
  const a=[],ix=[],geo=new T.BufferGeometry()
  for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){
   a.push(...fn(i/n,j/m).toArray())
   const k=j*(n+1)+i
   if(i&&j)ix.push(k-n-2,k-n-1,k,k,k-1,k-n-2)
  }
  geo.setAttribute('position',new T.Float32BufferAttribute(a,3));geo.setIndex(ix);geo.computeVertexNormals();add(geo,col)
 }
 function seam(fn,r=.001,col=welt,n=32){
  add(new T.TubeGeometry(new T.CatmullRomCurve3(Array.from({length:n+1},(_,i)=>fn(i/n))),n,r,6),col)
 }
 const {sin,cos,PI}=Math
 // Dissimilar roll sections, cut away at the web and split at the heel.
 for(const thumb of [true,false]){
  const a0=thumb?-1.46:1.38,a1=thumb?.58:4.75
  const section=[[.66,.009],[.71,-.007],[.82,-.033],[.92,-.041],[1.08,-.043],[1.17,-.034],[1.2,-.019],[1.17,.005],[1.04,.028],[.8,.042],[.63,.033],[.62,.016]]
  function point(t,j){
   const end=Math.min(1,t*13,(1-t)*13),a=a0+(a1-a0)*t
   const [r,z]=section[j],bulge=thumb?sin(PI*t)*.1-.06:.12*sin(PI*t*1.6+.32)
   const u=.91+(r-.91)*(.18+.82*Math.sqrt(end))+bulge*.36
   const p=pt(a,u,z*(.35+.65*end))
   p.x+=cos(a)*(thumb?.009:.014)*end
   p.y-=sin(a)*(.007+bulge*.094)*end
   return p
  }
  patch(60,11,(t,u)=>point(t,Math.round(11*u)),tan)
  seam(t=>point(t,2),.0017,dark);seam(t=>point(t,5),.0021)
  const N=thumb?9:17
  for(let i=0;i<N;i++)seam(u=>point((i+.27+u*.48)/N,3+Math.round(u*5)).add(V(.002*cos(a0+(a1-a0)*i/N),-.002*sin(a0+(a1-a0)*i/N),-.003*cos(PI*u))),.0024,welt,10)
 }
 // Web with overlapping horizontal slats and ladder lacing.
 const web=(u,v)=>pt(.47+1.06*u,.53+.68*v,.015-.053*v-.009*sin(PI*u))
 for(let i=0;i<4;i++){
  const f=(u,v)=>web(u,(i+v)/4).add(V(0,0,-.008*sin(PI*v)))
  patch(20,8,f,dark);seam(u=>f(u,.16),.00075,thread)
 }
 for(const u of [.09,.91])seam(v=>web(u,v).add(V(0,0,-.009)),.0034,tan)
 seam(u=>web(u,1),.006)
 // Dorsal leather and angled finger stalls. Cuff is shaped around the wrist.
 const back=(u,v)=>{
  const x=(u*2-1)*(.071+.031*sin(v*PI))-.028*v
  return V(x,.092-v*(.171+.024*sin(PI*u)),.047+.034*sin(PI*u)-.066*v*v+.012*(1-v))
 }
 patch(36,24,back,tan)
 for(const [l,r] of [[.03,.32],[.32,.52],[.52,.68],[.68,.97]]){
  const f=(u,v)=>back(l+(r-l)*u,v).add(V(0,0,.001+.012*sin(u*PI)*sin(v*PI)))
  patch(12,18,f,tan);seam(v=>f(.06,v),.0014,dark);seam(v=>f(.16,v),.00075,thread)
 }
 const strap=(u,v)=>V((u-.5)*.141,.063+.044*v+.012*(u-.5),.055+.05*sin(PI*u)-.009*v)
 patch(24,6,strap,dark)
 for(const v of [0,1]){seam(u=>strap(u,v),.0026,tan);seam(u=>strap(u,.1+.8*v),.0008,thread)}
 const fold=g.userData.fold7
 function sync(){for(const m of skin)m.morphTargetInfluences[0]=g.userData.curl7}
 g.userData.fold7=(goal,h)=>{fold(goal,h);sync()};sync()
}

// A single dynamic shirt. The armhole and sleeve share the same vertices.
// Transport each section along the animated skeleton, blending across joints.
const garments=new WeakMap()
export function skin(T,rig){
 if(!garments.has(rig))garments.set(rig,makeShirt(T,rig))
 garments.get(rig)()
}
function makeShirt(T,rig){
 const bones=rig.bones,ch=bones.Thorax,V=(...a)=>new T.Vector3(...a)
 const {sin,cos,PI}=Math,red=0xa32136,navy=0x11233d,ivory=0xffebcc
 for(const [name,b] of Object.entries(bones))if(/^(Thorax|Lumbar|(Right|Left)(Clavicle|Scapula|Arm|ForeArm))$/.test(name))
  for(const m of b.children)if(m.isMesh)m.visible=false
 const geo=new T.BufferGeometry(),mesh=new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.88}))
 mesh.name='Joined sleeves';mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false;ch.add(mesh)
 const rows=[[-.023,.148,.11],[.056,.161,.12],[-.084,.163,.122],[.035,.184,.128],[.082,.194,.132],[.137,.202,.132],[.18,.201,.118],[.206,.192,.098],[.234,.135,.087],[.25,.075,.074]]
 const ix=[],colors=[],vertices=[]
 function put(c){colors.push(...new T.Color(c).toArray());return vertices.push(V())-1}
 function bridge(A,B){
  A.forEach((a,i)=>{const j=(i+1)%A.length;ix.push(a,A[j],B[j],a,B[j],B[i])})
 }
 const id=(j,i)=>j*32+(i+32)%32
 rows.forEach((_,j)=>{
  for(let i=0;i<32;i++){
   put(j===9?navy:j===8&&i===0?ivory:red)
   if(!j||(j>=4&&j<=7&&i%16>=4&&i%16<12))continue
   const a=id(j-1,i),b=id(j-1,i+1);ix.push(a,b,b+32,a,b+32,a+32)
  }
 })
 // Reuse the original H29 jersey paint on the front panel.
 const shirt=ch.children.find(m=>m.isMesh&&m.material.map)
 if(shirt){
  const uv=new Float32Array((320+2*16*24)*2)
  rows.forEach(([y,w],j)=>{for(let i=0;i<32;i++){
   const k=id(j,i)*2;uv[k]=.25+w*sin(i*PI/16)*.99;uv[k+1]=(y+.11)/.37
  }})
  geo.setAttribute('uv',new T.BufferAttribute(uv,2))
  mesh.material=[mesh.material,shirt.material]
  const front=[],other=[]
  for(let i=0;i<ix.length;i+=3){
   const face=ix.slice(i,i+3)
   ;(face.every(k=>k>=64&&(k%32<=5||k%32>=27))?front:other).push(...face)
  }
  ix.splice(0,ix.length,...front,...other);geo.addGroup(0,front.length,1)
 }
 const sleeves=[]
 for(const s of [-1,1]){
  const side=s===1?'Left':'Right',i=s===1?8:24
  let hole=[]
  for(let k=0;k<8;k++)hole.push(id(3,i-4+k))
  for(let k=0;k<4;k++)hole.push(id(3+k,i+4))
  for(let k=0;k<8;k++)hole.push(id(7,i+4-k))
  for(let k=0;k<4;k++)hole.push(id(7-k,i-4))
  const sections=[[.03,.083,.43],[.09,.081,.8],[.24,.076,1],[.41,.072,1],[.47,.074,1],[.48,.075,1,navy],[.50,.075,1,ivory],[.52,.075,1,navy],[.54,.073,1,navy],[.54,.06,1,navy],[.76,.055,1,navy],[.91,.049,1,navy],[1,.048,1,navy],[1.25,.051,1,navy],[1.62,.052,1,navy],[2,.048,1,navy]]
  const bands=sections.map(([t,r,w,c])=>{
   const ring=hole.map(()=>put(c||red));bridge(hole,ring);hole=ring;return {t,r,w,ring}
  })
  sleeves.push({s,side,bands})
 }
 const pos=new T.Float32BufferAttribute(new Float32Array(vertices.length*3),3)
 if(shirt)geo.addGroup(geo.groups[0].count,ix.length-geo.groups[0].count,0)
 const relax=new Map()
 for(const {bands} of sleeves)for(const j of [0,1,2])for(const k of bands[j].ring)relax.set(k,new Set())
 for(let i=0;i<ix.length;i+=3)for(const k of ix.slice(i,i+3))for(let j=i;j<i+3;j++)if(k!==ix[j])relax.get(k)?.add(ix[j])
 geo.setIndex(ix);geo.setAttribute('position',pos);geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
 return ()=>{
  rig.root.updateWorldMatrix(true,true)
  const inv=ch.matrixWorld.clone().invert()
  const pt=(bone,v=V())=>v.applyMatrix4(bones[bone].matrixWorld).applyMatrix4(inv)
  rows.forEach(([y,w,d],j)=>{
   for(let i=0;i<32;i++){
    const a=i*PI/16,e=.003*sin(a*7+j*.85)
    const p=vertices[id(j,i)].set((w+e)*sin(a),y,(d+e)*cos(a))
    if(j<2)pt('Lumbar',p)
   }
  })
  for(const {s,side,bands} of sleeves){
   const A=pt(side+'Arm'),B=pt(side+'ForeArm'),C=pt(side+'Pronator')
   const U=B.clone().sub(A).normalize(),F=C.clone().sub(B).normalize(),X=V(s,0,0)
   const q=new T.Quaternion().setFromUnitVectors(X,U),turn=new T.Quaternion().setFromUnitVectors(U,F)
   for(const {t,r,w,ring} of bands){
    const base=t<=1?A.clone().lerp(B,t):B.clone().lerp(C,t-1)
    const rot=new T.Quaternion().slerp(q,w)
    if(t>=1)rot.premultiply(new T.Quaternion().slerp(turn,t===1?.5:1))
    ring.forEach((k,i)=>{
     const a=PI*(i/12-.25),radius=r+(t<.48?.003*sin(5*a+3*t):0)
     vertices[k].set(0,-cos(a)*radius,-s*sin(a)*radius).applyQuaternion(rot).add(base)
    })
   }
  }
  const smooth=V()
  for(let pass=0;pass<4;pass++)for(const [k,neighbors] of relax){
   smooth.set(0,0,0)
   for(const j of neighbors)smooth.add(vertices[j])
   vertices[k].lerp(smooth.multiplyScalar(1/neighbors.size),.55)
  }
  vertices.forEach((v,i)=>pos.setXYZ(i,v.x,v.y,v.z));pos.needsUpdate=true;geo.computeVertexNormals()
 }
}

