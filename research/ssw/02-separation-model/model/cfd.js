function installCfdView(){
 const embedded=/*__CFD_FIELDS__*/;
 const root=$('cfdCanvas'), picker=$('cfdCase'), detail=$('openCFD'), axisSelect=$('cfdPlane'), slider=$('cfdSlice'), metric=$('cfdMetric');
 const mode={cp:[-1.25,1.55,'Cₚ'],speed:[0,1.6,'|u|/U∞'],curl:[0,3,'|ω|R/U∞']};
 let cases=[],d,scene3,cam,rr,drawables,plane,drag,lastProbe,frame=0;
 const home=[-.42,.34,12], view=home.slice(), rgb=['#2859e8','#6ecce2','#e7e6cf','#df643c'].map(s=>new Color(s));
 const vec=(c,x,y,z)=>d.a[(x+d.dims[0]*(y+d.dims[1]*z))*4+c];
 const sample=(p,component)=>{
  const point=p.map((g,k)=>(g-d.origin[k])/d.spacing[k]), k0=point.map(Math.floor), s=point.map((v,i)=>v-k0[i]);
  if(k0.some((v,k)=>v<0||v+1>=d.dims[k]))return NaN;
  let sum=0;
  for(let a=0;a<8;a++){
   const cx=a&1,cy=(a>>1)&1,cz=a>>2;
   const v=vec(component,k0[0]+cx,k0[1]+cy,k0[2]+cz);
   if(!Number.isFinite(v))return NaN;
   sum+=v*(cx?s[0]:1-s[0])*(cy?s[1]:1-s[1])*(cz?s[2]:1-s[2])
  }
  return sum;
 };
 const val=(p,m)=>{
  if(m==='cp')return sample(p,3);
  if(m==='speed')return Math.hypot(sample(p,0),sample(p,1),sample(p,2));
  const diff=(c,k)=>{const a=p.slice(),b=p.slice(),h=d.spacing[k];a[k]-=h;b[k]+=h;return (sample(b,c)-sample(a,c))/(2*h)};
  return Math.hypot(diff(2,1)-diff(1,2),diff(0,2)-diff(2,0),diff(1,0)-diff(0,1));
 };
 const ramp=(n,min,max)=>{const t=Math.min(3,Math.max(0,3*(n-min)/(max-min))),i=Math.min(2,Math.floor(t));return rgb[i].clone().lerp(rgb[i+1],t-i)};
 function decode(item){
  const {dims,origin,spacing,values,label,description}=item;
  const valid=(a,f)=>Array.isArray(a)&&a.length===3&&a.every(f);
  if(typeof label!=='string'||label.length>120||typeof description!=='string'||description.length>3000||!valid(dims,n=>Number.isInteger(n)&&n>=5&&n<=300)||!valid(origin,Number.isFinite)||!valid(spacing,n=>Number.isFinite(n)&&n>0)||!origin.every((x,k)=>Math.abs(x)<10&&dims[k]*spacing[k]<30)||dims.reduce((a,b)=>a*b)>1e6||(item.radius??1)!==1)throw Error('격자 형식 확인 필요');
  const bytes=Uint8Array.from(atob(values),c=>c.charCodeAt(0)),expected=dims.reduce((a,b)=>a*b)*4;
  if(bytes.length!==expected*4)throw Error('격자 데이터 길이 불일치');
  const a=new Float32Array(expected), dv=new DataView(bytes.buffer);
  let usable=0;
  for(let i=0;i<a.length;i++)a[i]=dv.getFloat32(4*i,true);
  for(let i=0;i<a.length;i+=4)if(Number.isFinite(a[i])){
    if(!a.subarray(i,i+4).every(v=>Number.isFinite(v)&&Math.abs(v)<1e4))throw Error('비정상 유동 데이터');
    usable++
  }
  if(usable<12)throw Error('표시할 유동 영역이 없음');
  return {dims,origin,spacing,label,description,a,shape:item.shape,diagnostics:item.diagnostics};
 }
 function install(pack,append=false){
  if(!Array.isArray(pack?.cases)||!pack.cases.length||pack.cases.length>8)throw Error('cases 형식 확인 필요');
  const incoming=pack.cases.map(decode);
  cases=append?[...cases.slice(0,baselineCount),...incoming]:incoming;
  picker.replaceChildren(...cases.map((item,i)=>new Option(item.label,String(i))));
  picker.value=String(append?baselineCount:0);switchCase();
 }
 function cameraDraw(){
  if(!rr||!detail.open)return;
  const [az,el,dist]=view, tx=.9;
  cam.position.set(tx+dist*Math.sin(az)*Math.cos(el),dist*Math.sin(el),dist*Math.cos(az)*Math.cos(el));cam.lookAt(tx,0,0);
  rr.render(scene3,cam);
 }
 function resize(){
  if(!rr||!detail.open)return;const w=root.clientWidth,h=root.clientHeight;if(!w||!h)return;
  rr.setSize(w,h);cam.aspect=w/h;cam.updateProjectionMatrix();cameraDraw();
 }
 function addLine(coords,color){
  const geo=new BufferGeometry().setAttribute('position',new Float32BufferAttribute(coords,3));drawables.add(new Line(geo,new LineBasicMaterial({color})))
 }
 function paths(){
  const a=d.origin,b=d.dims.map((n,k)=>a[k]+(n-1)*d.spacing[k]),xs=Math.max(a[0]+d.spacing[0]*1.8,-3.7),g=[];
  if(xs>=b[0])return 0;
  for(let iy=-4;iy<=4;iy++)for(let iz=-4;iz<=4;iz++){
   let p=[xs,iy*.39,iz*.39], prev=null;
   for(let i=0;i<245;i++){
    const u=[0,1,2].map(j=>sample(p,j)),length=Math.hypot(...u);
    if(!Number.isFinite(length)||length<.015)break;
    const dt=.07/length, mid=p.map((x,j)=>x+.5*dt*u[j]), v=[0,1,2].map(j=>sample(mid,j));
    if(!v.every(Number.isFinite))break;
    if(prev)g.push(...prev,...p);prev=p;
    p=p.map((x,j)=>x+dt*v[j])
   }
  }
  const geo=new BufferGeometry().setAttribute('position',new Float32BufferAttribute(g,3));
  const mat=new LineBasicMaterial({color:0x91e5d1,transparent:true,opacity:.69});
  drawables.add(new LineSegments(geo,mat));return g.length/6;
 }
 function section(){
  const k='xyz'.indexOf(axisSelect.value);if(k<0)return 0;
  const j=(k+1)%3,l=(k+2)%3,n=Number(slider.value),m=metric.value,[min,max]=mode[m];
  const pos=[],colors=[], stride=Math.max(1,Math.ceil(Math.max(d.dims[j],d.dims[l])/78));
  const world=(x,y)=>{const q=d.origin.slice();q[k]+=n*d.spacing[k];q[j]+=x*d.spacing[j];q[l]+=y*d.spacing[l];return q};
  const points=(x,y)=>{const q=world(x,y);return [q,val(q,m)]};
  for(let x=1;x+stride<d.dims[j]-1;x+=stride)for(let y=1;y+stride<d.dims[l]-1;y+=stride){
   const v=[points(x,y),points(x+stride,y),points(x+stride,y+stride),points(x,y+stride)];
   if(v.some(([,n])=>!Number.isFinite(n)))continue;
   for(const i of [0,1,2,0,2,3]){pos.push(...v[i][0]);colors.push(...ramp(v[i][1],min,max).toArray())}
  }
  if(!pos.length)return 0;
  const g=new BufferGeometry().setAttribute('position',new Float32BufferAttribute(pos,3)).setAttribute('color',new Float32BufferAttribute(colors,3));
  plane=new Mesh(g,new MeshBasicMaterial({vertexColors:true,side:DoubleSide,transparent:true,opacity:.86,depthWrite:false}));plane.renderOrder=2;drawables.add(plane);return pos.length/9;
 }
 function rebuild(){
  if(!d||!rr)return;
  const [lo,hi,name]=mode[metric.value];$('cfdRange').textContent=`${name} · ${lo} — ${hi} (범위 밖은 끝 색)`;
  $('cfdProbe').textContent='단면에 커서를 올리면 값 표시';
  drawables.traverse(obj=>{obj.geometry?.dispose();obj.material?.dispose()});drawables.clear();plane=null;
  if($('cfdSurface').checked){
   const geo=new SphereGeometry(1,64,48), p=geo.getAttribute('position'), cols=[];
   for(let i=0;i<p.count;i++){
    const [x,y,z]=[p.getX(i),p.getY(i),p.getZ(i)], band=Math.abs(.45*x+.89302855*y)/.24;
    const h=d.shape==='ridge'&&band<1?.24*(1-band*band)**2:0;
    p.setXYZ(i,x*(1+h),y*(1+h),z*(1+h));
    cols.push(...new Color(0xdec9a8).lerp(new Color(0xb3553a),Math.min(1,h/.11)).toArray());
   }
   geo.computeVertexNormals();geo.setAttribute('color',new Float32BufferAttribute(cols,3));
   drawables.add(new Mesh(geo,new MeshStandardMaterial({vertexColors:true,roughness:.64})));
  }
  const marker=new ArrowHelper(V(1,0,0),V(-3.5,1.8,0),1.3,0xf5c977,.19,.12);drawables.add(marker);
  addLine([-3.5,-1.55,0,5,-1.55,0],0x506d71);
  const nLines=$('cfdLines').checked?paths():0,triangles=section();
  $('cfdState').textContent=`+X: 공기 유입 → 후류 · 길이 단위 R · 단면 ${triangles.toLocaleString()} 삼각형 · 유선 ${nLines.toLocaleString()} 구간`;
  lastProbe={nLines,triangles};cameraDraw();
 }
 function setSlice(){
  const k='xyz'.indexOf(axisSelect.value);slider.disabled=k<0;
  if(k>=0){slider.min=1;slider.max=d.dims[k]-3;slider.value=Math.max(1,Math.min(d.dims[k]-3,Math.round(-d.origin[k]/d.spacing[k])));}
 }
 function switchCase(){
  d=cases[Number(picker.value)];if(!d)return;
  setSlice();
  const info=d.diagnostics;
  $('cfdMeta').textContent=d.description+' · 샘플 격자 '+d.dims.join('×')+(Number.isFinite(info?.diameterReynolds)&&Number.isFinite(info?.solverSteps)?` · Re_D=${info.diameterReynolds} · ${info.solverSteps.toLocaleString()} 스텝`:'');
  if(rr)rebuild();
 }
 function init(){
  if(rr)return;scene3=new Scene();scene3.background=new Color('#101c26');
  cam=new PerspectiveCamera(35,1,.03,100);rr=new WebGLRenderer({antialias:true});
  rr.setPixelRatio(Math.min(devicePixelRatio,1.65));root.append(rr.domElement);
  drawables=new Group();scene3.add(drawables,new HemisphereLight('#fff7ed','#668193',2));
  const l=new DirectionalLight('#fff5dc',2.4);l.position.set(-4,5,3);scene3.add(l);
  new ResizeObserver(resize).observe(root);
  root.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY];root.setPointerCapture(e.pointerId)});
  root.addEventListener('pointerup',()=>{drag=null});
  root.addEventListener('pointercancel',()=>{drag=null});
  root.addEventListener('pointermove',e=>{
   if(drag){view[0]-=(e.clientX-drag[0])*.009;view[1]=Math.max(-1.52,Math.min(1.52,view[1]+(e.clientY-drag[1])*.009));drag=[e.clientX,e.clientY];cameraDraw();return}
   if(!plane)return;
   const r=root.getBoundingClientRect(),ray=new Raycaster();
   ray.setFromCamera(new Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),cam);
   const p=ray.intersectObject(plane)[0]?.point?.toArray(),n=p?val(p,metric.value):NaN;
   $('cfdProbe').textContent=Number.isFinite(n)?`${mode[metric.value][2]} ${n.toFixed(3)} · (${p.map(k=>k.toFixed(2)).join(', ')}) R`:'유효한 유체 셀이 아님';
  });
  root.addEventListener('wheel',e=>{e.preventDefault();view[2]=Math.min(23,Math.max(4,view[2]*Math.exp(e.deltaY*.001)));cameraDraw()},{passive:false});
  resize();rebuild();
 }
 detail.addEventListener('toggle',()=>{if(!detail.open)return;try{init();resize()}catch(e){$('cfdState').textContent='3D 렌더링 시작 실패: '+e.message}});
 picker.onchange=switchCase;axisSelect.onchange=()=>{if(!d)return;setSlice();rebuild()};
 for(const id of ['cfdMetric','cfdSlice','cfdLines','cfdSurface'])$(id).oninput=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(rebuild)};
 $('cfdReset').onclick=()=>{view.splice(0,3,...home);cameraDraw()};
 $('cfdFile').onchange=async e=>{try{const f=e.target.files[0];if(!f)return;if(f.size>34e6)throw Error('34 MB 이내 JSON 필요');install(JSON.parse(await f.text()),true)}catch(err){$('cfdState').textContent='불러오기 실패: '+err.message}finally{e.target.value=''}};
 const baselineCount=embedded.cases.length;
 if(baselineCount)install(embedded);
 window.cfdLab={status:()=>({name:d?.label,panel:detail.open,dims:d?.dims,view:[...view],...lastProbe}),sample:(p,key)=>d?val(p,key):NaN};
}
installCfdView();
