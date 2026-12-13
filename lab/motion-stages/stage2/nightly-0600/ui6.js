const $=id=>document.getElementById(id),parse=id=>JSON.parse($(id).textContent), suite=parse('motion'); let clip=suite.walk;
let tick=0,playing=false,from=0,clock=0;const panels={};
function viewport(id) {
 const scene=new Scene();scene.background=new Color('#1b303a');
 const camera=new PerspectiveCamera(35,1,.03,25),r=new WebGLRenderer({antialias:true});r.setPixelRatio(Math.min(devicePixelRatio,1.7));
 const div=$(id);div.append(r.domElement);
 scene.add(new HemisphereLight('#e4f7ff','#6b7777',2.1));
 const key=new DirectionalLight('#fff5df',2.9);key.position.set(2,5,-3);scene.add(key);
 const edge=new DirectionalLight('#b0e1ff',1.65);edge.position.set(-3,3,2);scene.add(edge);
 const grid=new GridHelper(14,56,0x789699,0x3c5961);scene.add(grid);
 const floor=new Mesh(new PlaneGeometry(14,14),new MeshBasicMaterial({color:0x17282d}));floor.rotation.x=-Math.PI/2;floor.position.y=-.007;scene.add(floor);
 const v={scene,camera,r,div};
 new ResizeObserver(()=>{const {clientWidth:w,clientHeight:h}=div;if(w&&h){camera.aspect=w/h;camera.updateProjectionMatrix();r.setSize(w,h);draw()}}).observe(div);
 return panels[id]=v;
}
function body(id,raw) {
 const v=viewport(id),bones=raw.joints.map(([n])=>{const b=new Bone();b.name=n;return b});
 for(let k=0;k<bones.length;k++){const [,p,h]=raw.joints[k];bones[k].position.fromArray(h);if(p>=0){bones[p].add(bones[k]);bones[k].position.sub(new Vector3(...raw.joints[p][2]))}}
 const geo=new BufferGeometry();geo.setIndex(raw.faces);geo.setAttribute('position',new Float32BufferAttribute(raw.positions,3));geo.setAttribute('skinIndex',new Uint16BufferAttribute(raw.skinIndex,4));geo.setAttribute('skinWeight',new Float32BufferAttribute(raw.skinWeight,4));
 const colors=[];for(let i=0;i<raw.positions.length;i+=3){let y=raw.positions[i+1]/1.66589;let w=raw.skinIndex[4*(i/3)];let n=bones[w].name;let c=y>.896?0xb88f77:y<.052?0x263c47:/Hand/.test(n)?0xb88f77:y<.585?0x526973:id==='neutral'?0x557d8c:0x6b7198;if(/Hips|Spine/.test(n)&&y<.57)c=0x526973; colors.push(...new Color(c).toArray())}
 geo.setAttribute('color',new Float32BufferAttribute(colors,3));geo.computeVertexNormals();
 const man=new SkinnedMesh(geo,new MeshStandardMaterial({vertexColors:true,roughness:.9,side:DoubleSide}));v.scene.add(man);man.add(bones[0]);man.updateMatrixWorld(true);man.bind(new Skeleton(bones));man.frustumCulled=false;
 const helper=new SkeletonHelper(man);helper.material.depthTest=false;helper.renderOrder=3;v.scene.add(helper);
 v.height=1.66589;
 const markerMap={};for(const side of ['Left','Right'])for(let j=0;j<2;j++){
  const m=new Mesh(new SphereGeometry(.019,14,8),new MeshBasicMaterial({color:0x8affcf,depthTest:false}));m.renderOrder=6;v.scene.add(m);markerMap[side+j]=m;
 }
 v.mark=(i)=>{
  for(const side of ['Left','Right'])for(let j=0;j<2;j++){
   const m=markerMap[side+j], d=clip.markers[side], p=d[id==='before'?'base':'post'][j];
   const span=clip.contacts.find(r=>r[0]===side&&r[1]===(j?'toe':'heel')&&i+clip.start>=r[2]&&i+clip.start<=r[3]);
   m.visible=!!span;if(!span)continue;
   const u=p[i],w=p[span[2]-clip.start];m.position.fromArray(u);m.material.color.set(Math.hypot(u[0]-w[0],u[2]-w[2])>.02?0xff525f:j?0xf6cc67:0x8affcf);
 }
 };v.bones=bones;
 v.pose=i=>{const p=(id==='before'?clip.root:clip.target_root)[i];bones[0].position.fromArray(p);for(let k=0;k<bones.length;k++)bones[k].quaternion.fromArray(clip[id==='before'?'a':'b'][k][i]);helper.visible=$('bones').checked;return p};
}
const en=()=>clip.end-clip.start;
const worst=()=>clip.contacts.reduce((a,b)=>!a||b[5]>a[5]?b:a,null);
function draw(){
 $('stamp').value=`${clip.start+tick}f · ${(tick*clip.dt).toFixed(2)}초`;
 const ws=worst(), d0=Math.max(0,...clip.contacts.map(r=>r[4]));
 $('result').textContent= ws ? `접지 후보 ${clip.contacts.length}구간 · 최대 이동 ${d0.toFixed(1)} → ${ws[5].toFixed(1)} mm · ${ws[5]>20?'2cm 기준 초과':'이 지표만 기준 이내'} · 미확정 ${clip.stats.unclassified_frames}프레임`:'접지 구간이 없어 판단 보류';
 $('contact').textContent=`${clip.source} / ${clip.start}–${clip.end}f · 현재 왼발 후보 ${clip.check.left[tick]} · 오른발 후보 ${clip.check.right[tick]}`;
 const ps=clip.root, x=ps.reduce((s,p)=>s+p[0],0)/ps.length,z=ps.reduce((s,p)=>s+p[2],0)/ps.length;
 for(const v of Object.values(panels)){if(!v.pose)continue;v.pose(tick);v.mark(tick);
 const at=new Vector3(x,.8,z);
 const offset={side:[4.8,.65,0],front:[0,.65,-4.8],rear:[0,.65,4.8],oblique:[3.75,1.5,-3.45],top:[.05,5,-.30]}[$('view').value];
 v.camera.position.copy(at).add(new Vector3(...offset));v.camera.lookAt(at);v.r.render(v.scene,v.camera)}
}
function go(n){tick=Math.max(0,Math.min(en(),n));$('frame').value=tick;draw()}
function pause(){playing=false;$('play').textContent='재생';cancelAnimationFrame(raf)}
let raf=0;
function loop(ms){if(!playing)return;const n=Math.min(en(),from+Math.floor((ms-clock)/1000*Number($('speed').value)/clip.dt));if(n!==tick)go(n);if(n===en())pause();else raf=requestAnimationFrame(loop)}
try{
 const model=parse('bodyN');body('before',model);body('after',model);go(0);
 $('play').onclick=()=>{if(playing){pause();return}if(tick===en())go(0);playing=true;from=tick;clock=performance.now();$('play').textContent='일시정지';raf=requestAnimationFrame(loop)};
 $('frame').oninput=()=>{pause();go(Number($('frame').value))};$('prev').onclick=()=>{pause();go(tick-1)};$('next').onclick=()=>{pause();go(tick+1)};
 $('view').onchange=$('bones').onchange=draw;$('speed').onchange=()=>{clock=performance.now();from=tick};
 $('testcase').onchange=()=>{pause();clip=suite[$('testcase').value];$('frame').max=en();go(0)};
 $('worst').onclick=()=>{pause();const w=worst();if(w)go(w[6]-clip.start)};
 window.inspectStage2=()=>({f:tick+clip.start, end:clip.end, start:clip.start,worst:worst(),rootA:panels.before.bones[0].position.toArray(),rootB:panels.after.bones[0].position.toArray(), labels:clip.check});
}catch(e){$('err').textContent='3D 화면을 열 수 없습니다: '+e.message;throw e}
