function makeFieldView(){
 const holder=$('fieldCanvas'), scene=new Scene(), eye=new PerspectiveCamera(60,1,.018,150);
 scene.background=new Color('#9ebecd');scene.fog=new Fog('#9ebecd',26,86);
 scene.add(new HemisphereLight('#fff6e5','#67826b',1.95));
 const sun=new DirectionalLight('#fff5dd',2.27);sun.position.set(-6,12,4);scene.add(sun);
 const lawn=new Group();scene.add(lawn);
 const geo=new PlaneGeometry(80,3.2), grass=[0x3d673a,0x426d3c,0x3f6a38].map(color=>new MeshStandardMaterial({color,roughness:1}));
 for(let i=-7;i<23;i++){const p=new Mesh(geo,grass[((i%3)+3)%3]);p.rotation.x=-Math.PI/2;p.position.z=-i*3.2;lawn.add(p)}
 const white=new MeshBasicMaterial({color:0xd6d9b6,transparent:true,opacity:.7});
 const markers=new Group();scene.add(markers);
 let range=18;
 for(let i=0;i<=45;i+=2){
  for(const side of [-1,1]){
   const p=new Mesh(new PlaneGeometry(.076,.035),white);p.rotation.x=-Math.PI/2;p.position.set(1.9*side,.004,-i);markers.add(p)
  }
 }
 const rail=new MeshStandardMaterial({color:0x344e45,roughness:.82});
 const markerGeom=new CylinderGeometry(.022,.028,1.15,10);
 const foamGeom=new CylinderGeometry(.035,.035,.19,10);
 const refs=new Group();scene.add(refs);
 const pads=new MeshStandardMaterial({color:0xe3c28a,roughness:.9});
 for(let j=0;j<2;j++){
  const pair=new Group();refs.add(pair);
  for(const x of [-2,2]){
   const post=new Mesh(markerGeom,rail),tip=new Mesh(foamGeom,pads);post.position.set(x,.575,0);tip.position.set(x,1.12,0);pair.add(post,tip)
  }
 }
 const band=new Mesh(new PlaneGeometry(3.8,.028),white);band.rotation.x=-Math.PI/2;scene.add(band);
 const horizon=new PlaneGeometry(100,2.1), hedge=new Mesh(horizon,new MeshBasicMaterial({color:0x3b624f}));hedge.position.set(0,1,-64);scene.add(hedge);
 const mound=new Mesh(new CircleGeometry(.85,48),new MeshStandardMaterial({color:0x967755,roughness:.99}));mound.rotation.x=-Math.PI/2;mound.position.y=.006;scene.add(mound);
 const mtl=surface(), physicalBall=new Mesh(new SphereGeometry(R,48,28),mtl.mat);scene.add(physicalBall);
 const shadow=new Mesh(new CircleGeometry(R*.87,24),new MeshBasicMaterial({color:0x203929,transparent:true,opacity:.24,depthWrite:false}));shadow.rotation.x=-Math.PI/2;scene.add(shadow);
 const rr=new WebGLRenderer({antialias:true});rr.outputColorSpace=SRGBColorSpace;rr.setPixelRatio(Math.min(devicePixelRatio,1.5));holder.appendChild(rr.domElement);
 let side='thrower',yaw=0,pitch=0,pointer=null,wasVisible=true,last=null;
 const aim=V(),vEye=V(),ballProj=V(),area=new Vector2();
 const buttonIds={thrower:'lookThrower',receiver:'lookReceiver'};
 const setSide=s=>{
  side=s;yaw=pitch=0;for(const k in buttonIds)$(buttonIds[k]).setAttribute('aria-pressed',String(k===side));
  $('fieldInfo').textContent=side==='receiver'?'받는 쪽에서 릴리스 지점을 바라봐.':'던지는 쪽에서 비교면을 바라봐.';
  drawField()
 };
 for(const k in buttonIds)$(buttonIds[k]).onclick=()=>setSide(k);
 $('lookReset').onclick=()=>{yaw=pitch=0;drawField()};
 const canvas=rr.domElement;
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointer=[e.clientX,e.clientY]};
 canvas.onpointermove=e=>{if(!pointer)return;const dx=e.clientX-pointer[0],dy=e.clientY-pointer[1];pointer=[e.clientX,e.clientY];yaw=Math.max(-1.35,Math.min(1.35,yaw+dx*.0035));pitch=Math.max(-.7,Math.min(.7,pitch+dy*.0035));drawField()};
 canvas.onpointerup=canvas.onpointercancel=()=>{pointer=null};
 new IntersectionObserver(([entry])=>{wasVisible=entry.isIntersecting;if(wasVisible)drawField()}).observe(holder);
 function render(f,t,force=false){
   if(!wasVisible&&!force)return;
   const width=holder.clientWidth,height=holder.clientHeight;
   if(width<1||height<1)return;
   if(rr.domElement.style.width!==width+'px'||rr.domElement.style.height!==height+'px'){rr.setSize(width,height);eye.aspect=width/height;eye.updateProjectionMatrix()}
   const o=f?.input??readOpts();range=o.opts.launchTgt;
   const frame=f?atTime(f,t):o.state;
   const receiver=side==='receiver';
   const [relX,relY]=o.state.p;
   if(receiver){eye.position.set(0,1.64,-range-.66);aim.set(relX,Math.max(1.22,relY),0)}
   else {eye.position.set(relX-.30,Math.max(1.38,relY+.12),.53);aim.set(0,1.52,-range)}
   aim.sub(eye.position).normalize();
   const yawQ=new Quaternion().setFromAxisAngle(V(0,1,0),yaw);
   aim.applyQuaternion(yawQ);
   const right=aim.clone().cross(V(0,1,0)).normalize();
   aim.applyQuaternion(new Quaternion().setFromAxisAngle(right,pitch));
   eye.lookAt(aim.add(eye.position));eye.updateMatrixWorld();
   band.position.set(0,.006,-range);refs.children[1].position.z=-range;mound.position.x=relX;
   physicalBall.position.fromArray(frame.p);physicalBall.quaternion.fromArray(frame.q);
   shadow.position.set(frame.p[0],.009,frame.p[2]);
   const depth=-vEye.copy(physicalBall.position).applyMatrix4(eye.matrixWorldInverse).z;
   const u=mtl.uniforms;
   u.pixels.value=rr.getDrawingBufferSize(area).y*eye.projectionMatrix.elements[5]*R/Math.max(.025,depth);
   const exposure=Number($('shutter').value),span=exposure&&f?Math.min(frame.t,1/exposure):0,w=o.w;
   u.sweep.value=span*P.length(w);
   for(let i=0;i<n&&span;i++){
    const past=P.advance(o.state.q,w,frame.t-span*(i+.5)/n);
    u.turn.value[i].fromArray(past).invert().multiply(physicalBall.quaternion)
   }
   ballProj.copy(physicalBall.position).project(eye);
   last={side,t:frame.t,p:frame.p.slice(),q:frame.q.slice(),pixels:u.pixels.value,ndc:ballProj.toArray(),eye:eye.position.toArray(),viewVisible:depth>0&&Math.abs(ballProj.x)<=1&&Math.abs(ballProj.y)<=1};
   $('fieldTime').textContent=frame.t.toFixed(3)+' s';
   rr.render(scene,eye);
 }
 new ResizeObserver(()=>drawField()).observe(holder);
 return {render,read:()=>last,force:()=>render(current,demo?0:shown,true)};
}
let fieldView=null;
function drawField(){
 if(!fieldView)return;
 try{fieldView.render(current,demo?0:shown)}catch(e){if(current)console.error(e)}
}
