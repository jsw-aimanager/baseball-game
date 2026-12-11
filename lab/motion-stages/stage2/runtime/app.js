const el=id=>document.getElementById(id);
let inputs={forward:false,look:0}, rnr, trace=[], f=null;
const source=JSON.parse(el('source').textContent), rig=JSON.parse(el('model').textContent), trials=[createLibrary(source,rig.joints),createLibrary(source,rig.joints,true)];
function reset(){const c=el('candidate').value==='continuous';rnr=runner(trials[Number(c)],c);trace=[];f=null;inputs={forward:false,look:0};}
reset();el('reset').onclick=reset;el('candidate').onchange=reset;
document.addEventListener('keydown',e=>{
 if(['ArrowLeft','ArrowRight','KeyW'].includes(e.code))e.preventDefault();
 if(e.code==='KeyW')inputs.forward=true;
 if(e.code==='ArrowLeft')inputs.look=wrap(inputs.look-5*Math.PI/180);
 if(e.code==='ArrowRight')inputs.look=wrap(inputs.look+5*Math.PI/180);
 if(e.code==='Digit1')el('camera').value='side';
 if(e.code==='Digit2')el('camera').value='eye';
 if(e.code==='KeyR')reset();
});
document.addEventListener('keyup',e=>{if(e.code==='KeyW')inputs.forward=false;});
window.addEventListener('blur',()=>{inputs.forward=false;});
const raw=JSON.parse(el('model').textContent);
const scene=new Scene();scene.background=new Color('#1c3640');scene.add(new HemisphereLight('#edf9ff','#819077',2.2));
const sun=new DirectionalLight('#fff4da',2.3);sun.position.set(4,6,-3);scene.add(sun);
const floor=new Mesh(new PlaneGeometry(40,40),new MeshBasicMaterial({color:0x244444}));floor.rotation.x=-Math.PI/2;floor.position.y=-.01;scene.add(floor);
scene.add(new GridHelper(40,80,0x658c91,0x4d7170));
const camera=new PerspectiveCamera(55,1,.06,50);
const renderer=new WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));el('view').append(renderer.domElement);
function resize(){const p=el('view');camera.aspect=p.clientWidth/p.clientHeight;camera.updateProjectionMatrix();renderer.setSize(p.clientWidth,p.clientHeight);}
new ResizeObserver(resize).observe(el('view'));resize();
const bones=raw.joints.map(([n])=>{const b=new Bone();b.name=n;return b});
for(let i=0;i<bones.length;i++){const [,p,h]=raw.joints[i];bones[i].position.fromArray(h);
 if(p>=0){bones[p].add(bones[i]);bones[i].position.sub(new Vector3(...raw.joints[p][2]));}}
const geo=new BufferGeometry();geo.setIndex(raw.faces);geo.setAttribute('position',new Float32BufferAttribute(raw.positions,3));
geo.setAttribute('skinIndex',new Uint16BufferAttribute(raw.skinIndex,4));geo.setAttribute('skinWeight',new Float32BufferAttribute(raw.skinWeight,4));
const cols=[];
for(let i=0;i<raw.positions.length;i+=3){const y=raw.positions[i+1], bone=bones[raw.skinIndex[i/3*4]].name;
 cols.push(...new Color(y>1.45||/Hand/.test(bone)?0xb99580:y<.09?0x263e43:y<.96?0x687e89:0x496790).toArray());}
geo.setAttribute('color',new Float32BufferAttribute(cols,3));geo.computeVertexNormals();
const man=new SkinnedMesh(geo,new MeshStandardMaterial({vertexColors:true,roughness:.9,side:DoubleSide}));
scene.add(man);man.add(bones[0]);man.updateMatrixWorld(true);man.bind(new Skeleton(bones));man.frustumCulled=false;
const worldYaw=new Quaternion(), axis=new Vector3(0,1,0);
function render(){
 if(!f)return;
 const eye=el('camera').value==='eye';
 const root=new Vector3(...f.root);
 bones[0].position.copy(root);worldYaw.setFromAxisAngle(axis,-f.yaw);
 for(let i=0;i<bones.length;i++){bones[i].quaternion.fromArray(f.b[i]);if(i===0)bones[i].quaternion.premultiply(worldYaw);}
 scene.updateMatrixWorld(true);
 man.visible=!eye; // This is a visibility/heading probe, NOT the Stage 7 body view.
 if(eye){
  camera.position.copy(root).add(new Vector3(0,.65,0));
  camera.lookAt(camera.position.clone().add(new Vector3(Math.sin(inputs.look),0,-Math.cos(inputs.look))));
 } else{
  const off=new Vector3(...(el('camera').value==='rear'?[.4,1.05,3]:[3.2,.7,.5]));
  camera.position.copy(root).add(off);camera.lookAt(root);
 }
 renderer.render(scene,camera);
 el('stat').value='프레임 '+f.tick+' · '+f.phase+' / '+f.name+':'+f.i+' · 접지 이동 '+(f.drift*1000).toFixed(1)+' mm · 회전 '+f.accepted+'회';
}
let old=null,acc=0;
function loop(ms){
 if(old!==null)acc+=Math.min(100,ms-old);old=ms;
 while(acc>=1000/60){acc-=1000/60;f=rnr.step(inputs);const {b,...t}=f;trace.push(t);if(trace.length>3600)trace.shift();}
 render();requestAnimationFrame(loop);
}
window.probeTrace=()=>structuredClone(trace);
requestAnimationFrame(loop);
