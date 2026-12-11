import * as T from '../v05-release/vendor/three.module.js';
const mat=(c)=>new T.MeshStandardMaterial({color:c,roughness:.78});
export function makeRig(color){
 const root=new T.Group(),bones=[],map={},parts=[];
 function bone(name,parent,p){const b=new T.Bone();b.name=name;b.position.set(...p);(parent||root).add(b);bones.push(b);map[name]=b;return b}
 const hips=bone('hips',null,[0,.94,0]),chest=bone('chest',hips,[0,.39,0]),neck=bone('neck',chest,[0,.27,0]),head=bone('head',neck,[0,.13,0]);
 for(const [s,x] of [['L',-1],['R',1]]){const c=bone(s+'clavicle',chest,[x*.23,.13,0]),u=bone(s+'upper_arm',c,[x*.06,0,0]),f=bone(s+'forearm',u,[0,-.29,0]),h=bone(s+'hand',f,[0,-.27,0]);for(let i=0;i<4;i++)bone(s+'finger'+i,h,[(i-1.5)*.025,-.07,0]);const th=bone(s+'thigh',hips,[x*.13,-.07,0]),sh=bone(s+'shin',th,[0,-.43,0]);bone(s+'foot',sh,[0,-.41,-.06]);}
 root.updateMatrixWorld(true);
 function piece(b,size,offset,c){const g=new T.SphereGeometry(1,16,12);g.scale(size[0]/2,size[1]/2,size[2]/2);g.translate(...offset);g.applyMatrix4(b.matrixWorld);parts.push({p:g.attributes.position,n:g.attributes.normal,index:g.index,idx:bones.indexOf(b),c});}
 function tube(chain,radii,c){const vertices=[],normals=[],indices=[],influences=[];let ring=0;
 for(let seg=0;seg<chain.length-1;seg++){const start=chain[seg].getWorldPosition(new T.Vector3()),end=chain[seg+1].getWorldPosition(new T.Vector3());const dir=end.clone().sub(start).normalize(),axis=new T.Vector3(0,0,1),u=new T.Vector3().crossVectors(dir,axis).normalize(),v=new T.Vector3().crossVectors(dir,u).normalize();
 for(let j=0;j<=8;j++){if(seg&&j===0)continue;const t=j/8,center=start.clone().lerp(end,t),radius=T.MathUtils.lerp(radii[seg],radii[seg+1],t);for(let k=0;k<16;k++){const angle=k/16*Math.PI*2,n=u.clone().multiplyScalar(Math.cos(angle)).addScaledVector(v,Math.sin(angle));vertices.push(...center.clone().addScaledVector(n,radius).toArray());normals.push(...n.toArray());const mix=t<.65?0:(t-.65)/.35*.5;influences.push([bones.indexOf(chain[seg]),bones.indexOf(chain[seg+1]),mix]);}if(ring)for(let k=0;k<16;k++){const x=(ring-1)*16+k,y=(ring-1)*16+(k+1)%16;indices.push(x,y,x+16,y,y+16,x+16);}ring++;}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vertices,3));g.setAttribute('normal',new T.Float32BufferAttribute(normals,3));g.setIndex(indices);parts.push({p:g.attributes.position,n:g.attributes.normal,index:g.index,influences,c});}
 tube([hips,chest,neck],[.18,.22,.075],color);piece(neck,[.13,.17,.13],[0,0,0],0xba805d);piece(head,[.21,.27,.22],[0,.02,0],0xc58c67);
 for(const side of ['L','R']){tube([map[side+'upper_arm'],map[side+'forearm'],map[side+'hand']],[.085,.064,.046],color);piece(map[side+'hand'],[.11,.15,.065],[0,-.045,0],0xc58c67);for(let i=0;i<(side==='R'?4:0);i++)piece(map[side+'finger'+i],[.024,.09,.029],[0,-.035,0],0xc58c67);tube([map[side+'thigh'],map[side+'shin'],map[side+'foot']],[.105,.082,.057],0xe4dfcf);piece(map[side+'foot'],[.16,.115,.29],[0,.025,-.05],0x25323b);}
 const pos=[],norm=[],skin=[],weights=[],colors=[],indices=[];for(const a of parts){const base=pos.length/3,co=new T.Color(a.c);for(let i=0;i<a.p.count;i++){pos.push(a.p.getX(i),a.p.getY(i),a.p.getZ(i));norm.push(a.n.getX(i),a.n.getY(i),a.n.getZ(i));const inf=a.influences?.[i]||[a.idx,a.idx,0];skin.push(inf[0],inf[1],0,0);weights.push(1-inf[2],inf[2],0,0);colors.push(co.r,co.g,co.b)}for(const x of a.index.array)indices.push(base+x)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(norm,3));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setAttribute('skinIndex',new T.Uint16BufferAttribute(skin,4));g.setAttribute('skinWeight',new T.Float32BufferAttribute(weights,4));g.setIndex(indices);const mesh=new T.SkinnedMesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:.8}));root.add(mesh);mesh.bind(new T.Skeleton(bones));mesh.castShadow=true;mesh.frustumCulled=false;
 const cap=new T.Mesh(new T.SphereGeometry(.115,20,10,0,Math.PI*2,0,Math.PI/2),mat(color));head.add(cap);cap.position.y=.095;
 const bill=new T.Mesh(new T.SphereGeometry(1,16,8),mat(color));bill.scale.set(.12,.012,.13);bill.position.set(0,.095,-.105);head.add(bill);
 const nose=new T.Mesh(new T.SphereGeometry(1,10,8),mat(0xc58c67));nose.scale.set(.025,.035,.035);nose.position.set(0,.025,-.105);head.add(nose);
 for(const x of [-.043,.043]){const eyeMesh=new T.Mesh(new T.SphereGeometry(.012,8,6),mat(0x273037));eyeMesh.position.set(x,.055,-.096);head.add(eyeMesh);}
 const glove=new T.Group();map.Lhand.add(glove);glove.position.set(0,-.07,0);glove.rotation.x=0;
 const points=[];for(let i=0;i<=12;i++){const r=i/12*.14;points.push(new T.Vector2(r,.065*(r/.14)**2))}const bowl=new T.Mesh(new T.LatheGeometry(points,20),new T.MeshStandardMaterial({color:0x96572e,side:T.DoubleSide,roughness:.9}));glove.add(bowl);bowl.rotation.x=-Math.PI/2;
 const rimShape=new T.Shape();rimShape.moveTo(-.085,-.10);rimShape.bezierCurveTo(-.16,-.02,-.15,.08,-.11,.15);rimShape.bezierCurveTo(-.055,.205,.07,.19,.105,.15);rimShape.bezierCurveTo(.145,.07,.12,-.065,.065,-.10);rimShape.closePath();const hole=new T.Path();hole.absellipse(0,.025,.085,.105,0,Math.PI*2,true,0);rimShape.holes.push(hole);
 const leather=new T.Mesh(new T.ExtrudeGeometry(rimShape,{depth:.025,bevelEnabled:true,bevelSize:.012,bevelThickness:.008,bevelSegments:3,steps:1,curveSegments:16}),mat(0x9b6034));leather.position.z=-.035;glove.add(leather);
 // Grouped finger stalls, H-web and hand-tied edge lacing; all authored geometry.
 for(let i=0;i<4;i++){const x=-.067+i*.041,curve=new T.CatmullRomCurve3([new T.Vector3(x,.09,-.049),new T.Vector3(x,.145,-.049),new T.Vector3(x*.85,.174,-.046)]);glove.add(new T.Mesh(new T.TubeGeometry(curve,10,.0025,5,false),mat(0x54321f)));}
 for(const x of [-.107,-.060]){const post=new T.Mesh(new T.BoxGeometry(.017,.09,.02),mat(0x744527));post.position.set(x,.085,-.065);glove.add(post);}const bridge=new T.Mesh(new T.BoxGeometry(.065,.018,.02),mat(0x744527));bridge.position.set(-.083,.085,-.066);glove.add(bridge);
 for(let i=0;i<28;i++){const a=i/28*Math.PI*2,lace=new T.Mesh(new T.TorusGeometry(.008,.002,4,8),mat(0x51311d));lace.position.set(.117*Math.cos(a),.035+.135*Math.sin(a),-.05);glove.add(lace);}
 const cuff=new T.Mesh(new T.TorusGeometry(.062,.018,8,18),mat(0x694028));cuff.position.y=-.095;glove.add(cuff);
 const pocket=new T.Object3D();pocket.position.set(0,0,-.025);glove.add(pocket);const grip=new T.Object3D();grip.position.set(0,-.085,-.015);map.Rhand.add(grip);const eye=new T.Object3D();eye.position.set(0,.06,-.11);head.add(eye);
 let gait=0,lastTime=0;function pose(t,{walk=0,jump=0,low=0,assist=0,throwing=0,recoil=0,strength=.5}={}){gait+=Math.max(0,t-lastTime)*10*walk;lastTime=t;hips.rotation.set(0,0,0);map.Rclavicle.position.y=.13;hips.position.z=0;hips.position.y=.94+jump-low*.82;chest.rotation.x=low*.5;chest.rotation.y=Math.sin(throwing*Math.PI)*-.6;for(const s of ['L','R']){const side=s==='L'?-1:1;map[s+'thigh'].rotation.x=Math.sin(gait+side)*walk*.5-low*1.48;map[s+'shin'].rotation.x=Math.max(0,-Math.sin(gait+side))*walk*.6+low*2.85;map[s+'upper_arm'].rotation.set((s==='R'?.40:.85)+assist*.55-recoil+(s==='R'?Math.sin(throwing*Math.PI*2)*1.8:0),0,side*.15);map[s+'forearm'].rotation.x=1.15-assist*.65-low*.8;map[s+'hand'].rotation.x=.2;for(let i=0;i<4;i++)map[s+'finger'+i].rotation.x=.25+throwing*.4;}root.updateMatrixWorld(true);
 if(throwing>0&&throwing<1){
 const keys=[ [0,[.30,1.22,-.18],[.15,1.37,-.36]], [.25,[.47,1.49,.03],[.48,1.75,.10]], [.46,[.42,1.69,-.05],[.40,1.91,.02]], [.52,[.31,1.72,-.13],[.23,1.91,-.37]], [.70,[.08,1.41,-.36],[-.22,1.19,-.46]], [1,[.30,1.22,-.18],[.15,1.37,-.36]] ];
 let i=0;while(i<keys.length-2&&throwing>keys[i+1][0])i++;let u=(throwing-keys[i][0])/(keys[i+1][0]-keys[i][0]);u=u*u*(3-2*u);const point=n=>new T.Vector3(...keys[i][n]).lerp(new T.Vector3(...keys[i+1][n]),u).applyMatrix4(root.matrixWorld);
 hips.position.y-=Math.sin(throwing*Math.PI)*.045;hips.position.z=-Math.sin(throwing*Math.PI)*.055;hips.rotation.y=Math.sin(throwing*Math.PI*2)*.20;chest.rotation.y=Math.sin(throwing*Math.PI*2+.2)*(.27+.20*strength);chest.rotation.x=Math.sin(throwing*Math.PI)*.13;
 map.Lthigh.rotation.x=-Math.sin(throwing*Math.PI)*(.20+.24*strength);map.Lshin.rotation.x=Math.sin(throwing*Math.PI)*.22;
 const delivery=Math.sin(throwing*Math.PI)**2;hips.position.z-=.18*delivery;hips.rotation.x=-.30*delivery;map.Rclavicle.position.y+=.18*delivery;
 root.updateMatrixWorld(true);
 function orient(b,target){const base=b.getWorldPosition(new T.Vector3()),q=b.parent.getWorldQuaternion(new T.Quaternion()).invert(),dir=target.sub(base).applyQuaternion(q).normalize();b.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),dir);root.updateMatrixWorld(true)}
 const ease=x=>{x=T.MathUtils.clamp(x,0,1);return x*x*(3-2*x)};
 const step=(.16+.12*strength)*ease(throwing/.32)*(1-ease((throwing-.78)/.22));
 for(const [side,x] of [['L',-.13],['R',.13]]){const thigh=map[side+'thigh'],shin=map[side+'shin'],foot=map[side+'foot'];const a=thigh.getWorldPosition(new T.Vector3()),goal=new T.Vector3(x,.035,-.06-(side==='L'?step:0)).applyMatrix4(root.matrixWorld),d=goal.clone().sub(a),dist=Math.min(.843,Math.max(.1,d.length()));d.normalize();let pole=new T.Vector3(0,0,-1).applyQuaternion(root.getWorldQuaternion(new T.Quaternion()));pole.addScaledVector(d,-pole.dot(d)).normalize();const along=(.43*.43-.414*.414+dist*dist)/(2*dist),height=Math.sqrt(Math.max(0,.43*.43-along*along));const knee=a.clone().addScaledVector(d,along).addScaledVector(pole,height);
 orient(thigh,knee);const inverse=shin.parent.getWorldQuaternion(new T.Quaternion()).invert(),direction=goal.clone().sub(shin.getWorldPosition(new T.Vector3())).applyQuaternion(inverse).normalize();shin.quaternion.setFromUnitVectors(new T.Vector3(0,-.41,-.06).normalize(),direction);root.updateMatrixWorld(true);foot.quaternion.copy(foot.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(root.getWorldQuaternion(new T.Quaternion())));root.updateMatrixWorld(true);}
 const tuck=Math.sin(throwing*Math.PI);map.Lupper_arm.rotation.x=.35;map.Lupper_arm.rotation.z=-.35*tuck;map.Lforearm.rotation.x=1.8;root.updateMatrixWorld(true);orient(map.Rupper_arm,point(1));orient(map.Rforearm,point(2));map.Rhand.rotation.x=-.15;root.updateMatrixWorld(true);
 }
 }
 function reach(target,side='L',socket=pocket){
 const u=map[side+'upper_arm'],f=map[side+'forearm'],h=map[side+'hand'],base=u.getWorldPosition(new T.Vector3());
 const handOffset=socket.getWorldPosition(new T.Vector3()).sub(h.getWorldPosition(new T.Vector3()));
 const goal=target.clone().sub(handOffset),d=goal.clone().sub(base),distance=Math.min(.555,Math.max(.035,d.length()));d.normalize();
 let pole=new T.Vector3(0,-1,0).addScaledVector(d,d.y);if(pole.length()<.01)pole.set(1,0,0);pole.normalize();
 const along=(.29*.29-.27*.27+distance*distance)/(2*distance),height=Math.sqrt(Math.max(0,.29*.29-along*along));
 const elbow=base.clone().addScaledVector(d,along).addScaledVector(pole,height);
 function orient(b,dir){const inverse=b.parent.getWorldQuaternion(new T.Quaternion()).invert();dir.applyQuaternion(inverse).normalize();b.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),dir);root.updateMatrixWorld(true)}
 orient(u,elbow.clone().sub(base));orient(f,goal.clone().sub(elbow));root.updateMatrixWorld(true);
 }
 function face(normal){const q=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,0,-1),normal.clone().normalize());glove.quaternion.copy(map.Lhand.getWorldQuaternion(new T.Quaternion()).invert().multiply(q));root.updateMatrixWorld(true)}
 const normal=()=>new T.Vector3(0,0,-1).applyQuaternion(glove.getWorldQuaternion(new T.Quaternion()));
 // The legacy trajectory is authoritative. Move/rotate the articulated delivery, never the ball.
 // Keep feet at their world-ground height; vertical error must be solved by the arm.
 function matchThrow(target,shoulderTarget,weight=1){
 root.updateMatrixWorld(true);const current=map.Rupper_arm.getWorldPosition(new T.Vector3()),delta=shoulderTarget.clone().sub(current).multiplyScalar(weight);delta.y=0;root.position.add(root.parent?delta.applyQuaternion(root.parent.getWorldQuaternion(new T.Quaternion()).invert()):delta);root.updateMatrixWorld(true);
 const goal=grip.getWorldPosition(new T.Vector3()).lerp(target,weight);
 for(let iteration=0;iteration<80;iteration++){if(grip.getWorldPosition(new T.Vector3()).distanceTo(goal)<.00005)break;for(const joint of [map.Rhand,map.Rforearm,map.Rupper_arm]){const center=joint.getWorldPosition(new T.Vector3()),from=grip.getWorldPosition(new T.Vector3()).sub(center),to=goal.clone().sub(center);if(from.lengthSq()<1e-12||to.lengthSq()<1e-12)continue;const q=new T.Quaternion().setFromUnitVectors(from.normalize(),to.normalize()),worldQ=joint.getWorldQuaternion(new T.Quaternion()),parentQ=joint.parent.getWorldQuaternion(new T.Quaternion()).invert();joint.quaternion.copy(parentQ.multiply(q.multiply(worldQ)));root.updateMatrixWorld(true);}}
 return grip.getWorldPosition(new T.Vector3()).distanceTo(target);
 }
 function firstPerson(){const indices=[],sk=g.attributes.skinIndex;for(let i=0;i<g.index.count;i+=3){const tri=[g.index.getX(i),g.index.getX(i+1),g.index.getX(i+2)];if(tri.every(v=>/upper_arm|forearm|hand|finger/.test(bones[sk.getX(v)].name)))indices.push(...tri);}const geo=g.clone();geo.setIndex(indices);const arms=new T.SkinnedMesh(geo,mesh.material);root.add(arms);arms.bind(mesh.skeleton,mesh.bindMatrix);arms.frustumCulled=false;return arms;}
 return {matchThrow,firstPerson,root,bones:map,mesh,pocket,grip,eye,glove,pose,reach,gripTo:t=>reach(t,'R',grip),face,normal};
}
