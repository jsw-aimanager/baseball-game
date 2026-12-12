// A possession token is discarded on every catch, release or new session.
const gripEditor=(()=>{
 const by=id=>document.getElementById(id), dialog=by('gripDialog'), edit=by('editGrip'),
 view=by('gripView'), status=by('gripStatus'), apply=by('gripApply');
 const presets=GRIP_PRESETS;
 let draft, drag, locked, rendererGrip, hand, generation=0, saved=null, opening=false;
 const scene=new T.Scene(), cameraGrip=new T.OrthographicCamera(-1,1,1,-1,.01,2);
 scene.background=new T.Color(0x203c44);
 scene.add(new T.HemisphereLight(0xfff5ed,0x91b8c6,2));
 const light=new T.DirectionalLight(0xffeee3,2);light.position.set(-1,2,3);scene.add(light);
 const sphere=ballMesh.clone();sphere.material=ballMesh.material.clone();
 sphere.material.color.set(0xffffff);sphere.children.forEach(c=>c.visible=true);
 scene.add(sphere);
 const material=new T.MeshStandardMaterial({color:0xdca884,side:T.DoubleSide});
 const owns=()=>ball.owner==='player'&&ball.phase==='held';
 const valid=entry=>entry&&entry.ball===ball&&entry.generation===generation&&owns()&&ball.attachment==='bare';
 const world=frame=>valid(saved)?frame.orientation.clone().multiply(saved.local).normalize().toArray():null;
 const available=()=>running&&menuState==='play'&&owns()&&!actors.player.action&&!charge&&!aiming&&!pick;
 function request(){
  log('grip-request',{menuState,can:available()});if(!available())return;
  if(ball.attachment==='glove'){
   actors.player.action={kind:'extract',editOnly:true,at:sim,bodyYaw:-cameraYaw,
     fromGripLocal:player.root.worldToLocal(wp(player.grip))};
   log('grip-transfer-request');
  }else if(ball.attachment==='bare')opening=true;
 }
 function render(){sphere.quaternion.copy(draft.local);rendererGrip.render(scene,cameraGrip)}
 function resizeGrip(){
  const w=view.clientWidth,h=view.clientHeight,span=.078;
  rendererGrip.setSize(w,h,false);
  const x=span*Math.max(1,w/h),y=span*Math.max(1,h/w);
  Object.assign(cameraGrip,{left:-x,right:x,top:y,bottom:-y});
  cameraGrip.updateProjectionMatrix();render();
 }
 function open(){
  opening=false;
  if(!available()||ball.attachment!=='bare')return;
  const frame=contactFrame('player','bare');
  draft={ball,generation,local:valid(saved)?saved.local.clone():
    frame.orientation.clone().invert().multiply(new T.Quaternion(...ball.q)).normalize()};
  locked=document.pointerLockElement===canvas;
  pausedAt=performance.now();menuState='grip';
  keys.clear();recordMotion(sim);resetRun();shiftKeys.clear();lookKeys.clear();crouchHeld=false;
  if(locked)document.exitPointerLock();
  edit.hidden=true;dialog.showModal();
  rendererGrip??=new T.WebGLRenderer({canvas:view,antialias:true,preserveDrawingBuffer:true});
  if(hand){scene.remove(hand);hand.geometry.dispose()}
  const h=humanBodies.player,inv=frame.orientation.clone().invert();
  const vertices=new Map(h.handVertices.map(i=>[i,h.sampleVertex(i).sub(frame.position).applyQuaternion(inv)]));
  const faces=h.handFaces,coords=[],triangle=new T.Triangle(),origin=new T.Vector3(),out=new T.Vector3();
  let gap=Infinity;
  for(let i=0;i<faces.length;i+=3){
   const tri=faces.slice(i,i+3).map(j=>vertices.get(j));
   triangle.set(...tri).closestPointToPoint(origin,out);
   gap=Math.min(gap,out.length()-BallPhysics.R);
   for(const p of tri)coords.push(...p.toArray());
  }
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(coords,3));geo.computeVertexNormals();
  hand=new T.Mesh(geo,material);scene.add(hand);
  cameraGrip.position.set(.07,.055,.32);cameraGrip.lookAt(0,0,0);
  apply.disabled=!(gap>=0&&gap<.006);
  status.textContent=apply.disabled?'손 접촉 범위를 벗어났습니다. 취소 후 다시 시도하세요.':'현재 자세 유지 · 공만 회전';
  log('grip-open',{gap,generation});resizeGrip();
 }
 function stop(){
  if(drag&&view.hasPointerCapture(drag.id))view.releasePointerCapture(drag.id);
  drag=null;
 }
 function close(commit,restore=true){
  if(!dialog.open)return;
  stop();
  if(commit&&valid(draft)&&!apply.disabled){
   saved=draft;ball.q=world(contactFrame('player','bare'));
   log('grip-apply',{local:saved.local.toArray(),q:ball.q,generation});
  }else log('grip-cancel');
  draft=null;dialog.close();pauseTotal+=performance.now()-pausedAt;menuState='play';
  canvas.focus();if(locked&&restore)requestLock();
 }
 function preset(key){
  // Left lab -> right palm coordinates, reflection across the sagittal plane.
  const [x,y,z,w]=presets[key].ballQuaternionHand;
  draft.local.set(x,-y,-z,w).normalize();render();
  if(!apply.disabled)status.textContent=presets[key].name+' · 실밥 위상';
 }
 by('fourGrip').onclick=()=>preset('four');by('twoGrip').onclick=()=>preset('two');
 by('gripCancel').onclick=()=>close(false);apply.onclick=()=>close(true);
 edit.onclick=request;
 dialog.oncancel=e=>{e.preventDefault();close(false)};
 view.onpointerdown=e=>{
  if(drag||e.button!==0)return;
  const r=view.getBoundingClientRect(),ray=new T.Raycaster();
  ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},cameraGrip);
  if(ray.intersectObjects([sphere,hand],false)[0]?.object!==sphere)return;
  drag={id:e.pointerId,x:e.clientX,y:e.clientY};view.setPointerCapture(e.pointerId);
 };
 view.onpointermove=e=>{
  if(drag?.id!==e.pointerId)return;
  const axis=new T.Vector3(e.clientY-drag.y,e.clientX-drag.x,0).applyQuaternion(cameraGrip.quaternion);
  const angle=axis.length()*2*cameraGrip.top/view.clientHeight/BallPhysics.R;
  if(angle)draft.local.premultiply(new T.Quaternion().setFromAxisAngle(axis.normalize(),angle)).normalize();
  drag.x=e.clientX;drag.y=e.clientY;render();
 };
 view.onlostpointercapture=view.onpointercancel=view.onpointerup=e=>{if(drag?.id===e.pointerId)stop()};
 for(const type of ['keydown','keyup'])window.addEventListener(type,e=>{
  if(dialog.open){
   e.stopImmediatePropagation();
   if(e.code==='Escape'){e.preventDefault();close(false)}
  }else if(menuState==='play'&&owns()&&e.code==='KeyR'&&!e.ctrlKey&&!e.metaKey&&!e.altKey){
   e.stopImmediatePropagation();e.preventDefault();if(type==='keydown'&&!e.repeat)request();
  }
 },true);
 for(const type of ['pointerdown','pointerup','pointermove','mousedown','mouseup','mousemove','click','wheel'])
  for(const node of [dialog,edit])node.addEventListener(type,e=>e.stopPropagation());
 window.addEventListener('blur',()=>close(false,false));
 document.addEventListener('visibilitychange',()=>{if(document.hidden)close(false,false)},true);
 window.addEventListener('resize',()=>{if(dialog.open)resizeGrip()});
 return {world,edited:()=>!!valid(saved),reset(){generation++;saved=null;opening=false},
  update(){if(opening)open();edit.hidden=!available()},
  transferred(){opening=true}};
})();
