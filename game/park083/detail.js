
// Stitched cuff binding, cap and bill follow existing bones; no new contact geometry.
const shadowTex=fieldTexture(64,64,(g)=>{let a=g.createRadialGradient(32,32,0,32,32,32);a.addColorStop(0,'#000b');a.addColorStop(.46,'#0005');a.addColorStop(1,'#0000');g.fillStyle=a;g.fillRect(0,0,64,64)});
const feetDay=[];
const grain=fieldTexture(256,256,(g)=>{for(let i=0;i<65536;i++){let c=180+Math.floor(rand()*76);g.fillStyle='rgb('+c+','+c+','+c+')';g.fillRect(i%256,i>>8,1,1)}});
grain.wrapS=grain.wrapT=T.RepeatWrapping;
function leather(mat){
 mat.roughness=.54;mat.onBeforeCompile=sh=>{
 sh.uniforms.pore={value:grain};sh.vertexShader='varying vec3 localHide;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalHide=position;');
 sh.fragmentShader='uniform sampler2D pore;varying vec3 localHide;\n'+sh.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 float hide=texture2D(pore,localHide.xy*6.+localHide.z*.77).r;
 diffuseColor.rgb*=vec3(1.15,.91,.75)*(.70+.39*hide);
 diffuseColor.rgb*=.68+.32*smoothstep(.02,.115,length(localHide.xy));`).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor+=.18*(1.-hide);')
 }}
for(const h of Object.values(humanBodies)){
 const sk=h.body.skeleton;
 for(const side of ['Left','Right']){
  let foot=sk.getBoneByName(side+'Foot');
  const blob=new T.Mesh(new T.PlaneGeometry(.55,.71),new T.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false}));
  blob.rotation.x=-Math.PI/2;scene6.add(blob);feetDay.push([foot,blob]);
 }
 if(h===humanBodies.partner){
 const head=sk.getBoneByName('Head'),cloth=new T.MeshStandardMaterial({color:0x182c44,roughness:.94});
 const cap=new T.Mesh(new T.SphereGeometry(1,20,10,0,Math.PI*2,0,1.77),cloth);cap.scale.set(.104,.095,.116);cap.position.set(.002,.159,-.035);
 const bill=new T.Mesh(new T.SphereGeometry(1,20,6),cloth);bill.scale.set(.093,.009,.09);bill.position.set(0,.147,-.136);bill.rotation.x=-.13;
 head.add(cap,bill);
 // Ribbed knit over the original torso. The existing skeleton drives every row.
 const pos=[],normals=[],si=[],sw=[],colors=[],indices=[];
 const ring=[[.985,.17,.127],[1.013,.172,.128],[1.05,.178,.132],[1.12,.165,.122],[1.19,.167,.12],[1.26,.178,.133],[1.33,.193,.138],[1.4,.204,.14],[1.47,.216,.136],[1.503,.21,.119],[1.537,.145,.096],[1.55,.098,.083]];
 const joints=['Hips','Spine','Spine1','Spine2'].map(n=>sk.bones.indexOf(sk.getBoneByName(n)));
 for(let j=0;j<ring.length;j++)for(let i=0;i<48;i++){
  const [y,rx,rz]=ring[j],a=i*Math.PI/24;
  const wave=.004*Math.sin(11*a+2*j)+.003*Math.cos(19*a+j),u=Math.min(2.999,Math.max(0,(y-1)*7)),k=Math.floor(u);
  pos.push((rx+wave)*Math.sin(a),y-.015*Math.cos(a)*Number(j>9),-.015-(rz+wave)*Math.cos(a));
  const color=new T.Color(j<2||j===11?0x203146:i===0||i===47?0xede8d9:0xb83e36);
  colors.push(color.r,color.g,color.b);si.push(joints[k],joints[k+1],0,0);sw.push(1-u+k,u-k,0,0);
  if(j){const m=j*48+i,n=j*48+(i+1)%48;indices.push(m-48,m,n,n,n-48,m-48)}
 }
 if(joints.every(i=>i>=0)){
 const geom=new T.BufferGeometry();geom.setIndex(indices);
 for(const [key,ar,n] of [['position',pos,3],['color',colors,3],['skinWeight',sw,4]])geom.setAttribute(key,new T.Float32BufferAttribute(ar,n));
 geom.setAttribute('skinIndex',new T.Uint16BufferAttribute(si,4));geom.computeVertexNormals();
 const top=new T.SkinnedMesh(geom,new T.MeshStandardMaterial({vertexColors:true,roughness:.95,side:T.DoubleSide}));
 top.bind(sk,h.body.bindMatrix);top.frustumCulled=false;h.body.parent.add(top);
 }
 cap.castShadow=bill.castShadow=true;
 }
 h.visualGlove.traverse(o=>{if(o.isMesh)leather(o.material)});
 const cord=new T.InstancedMesh(new T.SphereGeometry(1,6,5),new T.MeshStandardMaterial({color:0xc59456,roughness:.66}),48);
 for(let i=0;i<48;i++){
  const a=i*Math.PI/24,ob=new T.Object3D();ob.position.set(.066*Math.cos(a),-.054,.018+.063*Math.sin(a));
  ob.scale.set(.002,.0033,.002);ob.rotation.x=Math.PI/2;ob.rotation.y=-a;ob.updateMatrix();cord.setMatrixAt(i,ob.matrix);
 }
 h.visualGlove.add(cord)
}
const omegaDay=new T.Vector3(),invDay=new T.Quaternion(),omegaWeight={value:0};
tex.wrapS=T.RepeatWrapping;tex.anisotropy=4;
ballMesh.material.roughness=.68;
ballMesh.material.onBeforeCompile=sh=>{
 sh.uniforms.omegaDay={value:omegaDay};sh.uniforms.spinMix=omegaWeight;
 sh.vertexShader='varying vec3 cover;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncover=position;');
 sh.fragmentShader=`varying vec3 cover;uniform vec3 omegaDay;uniform float spinMix;
 vec2 uvDay(vec3 p){return vec2(1.+atan(p.z,-p.x)/6.28318530718,.5+asin(clamp(p.y,-1.,1.))/3.14159265359);}
 `+sh.fragmentShader.replace('#include <map_fragment>',`
 vec3 n=normalize(cover);float speed=length(omegaDay);
 vec3 axis=omegaDay/max(speed,1e-6);
 vec3 lightNow=texture2D(map,vMapUv).rgb;
 if(spinMix>0.){
  vec3 sum=vec3(0.);
  for(int i=1;i<=5;i++){
   float theta=speed*float(i)*.00021;
   vec3 q=n*cos(theta)+cross(axis,n)*sin(theta)+axis*dot(axis,n)*(1.-cos(theta));
   sum+=texture2D(map,uvDay(q)).rgb*(6.-float(i))/15.;
  }
  lightNow=mix(lightNow,sum,.43*spinMix);
 }
 diffuseColor.rgb*=lightNow;
 `);
};
const dayPoint=new T.Vector3();
function landscape(){
 skyDome.position.copy(camera.position);
 blades.frustumCulled=false;
 for(const [foot,blob] of feetDay){
  foot.getWorldPosition(dayPoint);blob.position.set(dayPoint.x,.008,dayPoint.z);blob.material.opacity=running?Math.max(0,1-(dayPoint.y-.065)*4):0;
 }
 const d=camera.position.distanceTo(ball.p);
 const flight=!inspect&&!ball.owner&&['flight','bounce'].includes(ball.phase);
 let gain=0;
 if(flight){
  const nearHand=Math.min(...Object.values(humanBodies).flatMap(h=>[h.visiblePocket,h.body.skeleton.getBoneByName('RightHand')].map(node=>node.getWorldPosition(dayPoint).distanceTo(ball.p))));
  gain=.12*T.MathUtils.smoothstep(d,2,16)*T.MathUtils.smoothstep(nearHand,.12,.76);
 }
 ballMesh.scale.setScalar(1+gain);
 omegaDay.fromArray(ball.w).applyQuaternion(invDay.copy(ballMesh.quaternion).invert());
 omegaWeight.value=flight?T.MathUtils.smoothstep(omegaDay.length(),35,195):0;
 points.visible=d<.6&&omegaWeight.value<.15;
}
