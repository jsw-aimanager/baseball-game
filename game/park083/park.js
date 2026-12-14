
// Park environment. Positions and sizes are in metres. No physics nodes.
const rand=repeatableFieldRandom(), loaderDay=new T.TextureLoader();
let redrawDay=0;
function photo(s){let t=loaderDay.load(s,()=>{redrawDay++;});t.colorSpace=T.SRGBColorSpace;return t}
const park=photo('SKYDATA'),sod=photo('SODDATA');
const skyDome=new T.Mesh(new T.SphereGeometry(84,64,32),new T.MeshBasicMaterial({map:park,side:T.BackSide,depthWrite:false,fog:false}));
skyDome.rotation.y=-1.05;skyDome.renderOrder=-100;scene6.add(skyDome);
sun.position.set(14,11,5);sun.intensity=2.52;sun.color.setHex(0xfff1dc);
sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.004;
scene6.fog=new T.FogExp2(0xc5d2d4,.006);
sod.wrapS=sod.wrapT=T.RepeatWrapping;sod.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),8);
const lawn=new T.MeshStandardMaterial({map:sod,roughness:1});
lawn.onBeforeCompile=sh=>{
 sh.vertexShader='varying vec3 plot;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nplot=(modelMatrix*vec4(position,1.)).xyz;');
 sh.fragmentShader='varying vec3 plot;\n'+sh.fragmentShader.replace('#include <map_fragment>',`
 vec2 q=plot.xz;
 vec3 g=texture2D(map,q*.26).rgb;
 vec3 wide=texture2D(map,q*.031+0.24).rgb;
 float tone=dot(g,vec3(.36,.52,.12));
 float stripe=smoothstep(-.15,.15,sin(q.y*.88+sin(q.x*.3)*.02));
 float stripe2=smoothstep(-.13,.13,sin(q.x*.88));
 vec3 green=mix(vec3(.19,.49,.125),vec3(.64,.89,.27),smoothstep(.06,.35,wide.g));
 vec3 grass=(g*.11+green*tone*1.55)*(.80+.17*stripe+.085*stripe2);

 float deck=max(abs(q.x)-11.,abs(q.y+8.)-23.);
 float warning=1.-smoothstep(.35,.47,abs(deck+tone*.26));
 float line=1.-smoothstep(.018,.035+fwidth(deck),abs(deck+.62));
 diffuseColor.rgb=mix(grass,vec3(2.15,1.08,.53)*tone,warning);
 diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.66,.67,.56),line*.68);
 `);
};
const lawnMesh=new T.Mesh(new T.PlaneGeometry(140,140),lawn);lawnMesh.rotation.x=-Math.PI/2;lawnMesh.receiveShadow=true;scene6.add(lawnMesh);
// Coarse weave and posts mark the same playable wall/overhead boundaries.
const meshNet=fieldTexture(256,256,(g,w,h)=>{g.strokeStyle='#172722';g.lineWidth=1.5;for(let j=-256;j<=512;j+=32){g.beginPath();g.moveTo(j,0);g.lineTo(j+256,256);g.moveTo(j,0);g.lineTo(j-256,256);g.stroke()}});
meshNet.wrapT=meshNet.wrapS=T.RepeatWrapping;
const panels=[],pads=[],poles=[],band=[];
function slab(pool,x,y,z,w,h,d){pool.push(new T.Matrix4().makeScale(w,h,d).setPosition(x,y,z))}
function batch(pool,col){const o=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshStandardMaterial({color:col,roughness:.8}),pool.length);pool.forEach((m,i)=>o.setMatrixAt(i,m));o.receiveShadow=true;scene6.add(o)}
function screenDay(w,h,x,y,z,ry,rx=0){
 let map=meshNet.clone();map.repeat.set(w/2,h/2);
 const f=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,opacity:rx?.045:.18,side:T.DoubleSide,depthWrite:false}));f.position.set(x,y,z);f.rotation.set(rx,ry,0);scene6.add(f);
}
for(const sign of [-1,1])for(const side of [true,false]){
 const w=side?48:24,h=side?1.25:2.55;
 const add=(pool,t,y,width,height,depth)=>slab(pool,side?12*sign:t,y,side?t-8:24*sign-8,side?depth:width,height,side?width:depth);
 for(let t=-w/2;t<w/2;t+=1.5)add(pads,t+.75,h/2,1.486,h,.28);
 add(band,0,h+.021,w,.042,.31);add(panels,0,h/2,w,h,.20);
 for(let t=-w/2;t<=w/2;t+=6)add(poles,t,4,.074,8,.074);
 add(poles,0,8,w,.036,.036);
 screenDay(w,8-h,side?12*sign:0,4+h/2,side?-8:24*sign-8,side?Math.PI/2:0);
}
screenDay(24,48,0,8,-8,0,Math.PI/2);
batch(poles,0x465355);batch(pads,0x1c4943);batch(panels,0x122e28);batch(band,0xb99c5b);
const bladeGeo=new T.BufferGeometry();bladeGeo.setAttribute('position',new T.Float32BufferAttribute([-.004,0,0,.004,0,0,.008,.036,.005,0,0,-.005,0,0,.005,-.008,.028,.002],3));
const blades=new T.InstancedMesh(bladeGeo,new T.MeshBasicMaterial({side:T.DoubleSide}),22500);
const stalk=new T.Object3D(),bladeC=new T.Color();
for(let j=0;j<blades.count;j++){
 const x=rand()*10-5,z=rand()*10-5;
 stalk.position.set(x,0,z);stalk.rotation.y=rand()*6.28;stalk.scale.set(1,.35+rand()*.74,1);stalk.updateMatrix();
 blades.setMatrixAt(j,stalk.matrix);blades.setColorAt(j,bladeC.setHex(rand()<.56?0x455f2a:0x637c35).multiplyScalar(.56+rand()*.55))
}
blades.material.onBeforeCompile=sh=>{sh.vertexShader=sh.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 vec3 root=(instanceMatrix*vec4(0.,0.,0.,1.)).xyz; root.xz+=10.*floor((cameraPosition.xz-root.xz+5.)/10.); transformed.xz+=root.xz-instanceMatrix[3].xz;
 transformed.y*=1.-smoothstep(2.8,4.8,distance(cameraPosition.xz,root.xz));
 if(abs(root.x)>10.5||abs(root.z+8.)>22.5)transformed.y=0.;`)};
scene6.add(blades);
