// Signed triangle-to-cover gap in the same posed mesh that is drawn.
// Rigid spherical cover: ignores compressed skin, stitch relief and friction.
const contactFit=(()=>{
  const pos=pose.attributes.position, idx=pose.index.array, wk=pose.attributes.skinWeight,
    si=pose.attributes.skinIndex, meshPoints=Array.from({length:pos.count},()=>V());
  const byBone=bones.map(b=>{const m=/^Hand(Index|Middle|Ring|Pinky|Thumb)([123])$/.exec(b.name);return m?[m[1],Number(m[2])]:['Palm',0]});
  const regions=new Set(['Index','Middle','Thumb','Ring','Pinky','Palm']);
  const faces=[];
  for(let t=0;t<idx.length;t+=3){
    const tri=[idx[t],idx[t+1],idx[t+2]], sum={}, seg={};
    for(const k of tri) for(let j=0;j<4;j++){
      const w=wk.array[k*4+j]/3;
      if(w<=0)continue;
      const [name,i]=byBone[si.array[k*4+j]];
      sum[name]=(sum[name]||0)+w;
      seg[name+':'+i]=(seg[name+':'+i]||0)+w;
    }
    const region=Object.keys(sum).sort((a,b)=>sum[b]-sum[a])[0]||'Palm';
    faces.push({tri,region,pad:region!=='Palm'&&seg[region+':3']>=.50});
  }
  const triangle=new Triangle(), closest=V();
  const point=new Mesh(new SphereGeometry(.00115,12,8),new MeshBasicMaterial({color:'#ff796d',depthTest:false}));
  point.renderOrder=20;point.visible=false;scene.add(point);
  function sampleGeometry(){
    skin.updateMatrixWorld(true);skin.skeleton.update();
    for(let i=0;i<pos.count;i++){
      const p=meshPoints[i].fromBufferAttribute(pos,i);
      skin.applyBoneTransform(i,p);p.applyMatrix4(skin.matrixWorld);
    }
  }
  function measure(center=ctr){
    const groups={};let worst=null,totalPenetrating=0;
    for(const name of regions)groups[name]={min:null,pad:null,penetrating:0,triangles:0,padTriangles:0};
    for(let i=0;i<faces.length;i++){
      const {tri,region,pad}=faces[i], r=groups[region];
      const a=meshPoints[tri[0]],b=meshPoints[tri[1]],c=meshPoints[tri[2]];
      triangle.set(a,b,c);triangle.closestPointToPoint(center,closest);
      let distance=closest.distanceTo(center);
      if(!Number.isFinite(distance)){
        // Degenerate faces can occur under blended skinning. Fall back to exact segment distance.
        distance=Infinity;
        for(const [p,q] of [[a,b],[b,c],[c,a]]){
          const pq=q.clone().sub(p),den=pq.lengthSq();
          const u=den>0?Math.min(1,Math.max(0,center.clone().sub(p).dot(pq)/den)):0;
          const candidate=p.clone().addScaledVector(pq,u),d=candidate.distanceTo(center);
          if(d<distance){distance=d;closest.copy(candidate)}
        }
      }
      const mm=1000*(distance-R);
      const make=()=>({mm,point:closest.toArray(),triangle:i});
      r.triangles++;if(pad)r.padTriangles++;
      if(!r.min||mm<r.min.mm)r.min=make();
      if(pad&&(!r.pad||mm<r.pad.mm))r.pad=make();
      if(mm<-.001){r.penetrating++;totalPenetrating++}
      if(!worst||mm<worst.mm)worst={...make(),region};
    }
    return {center:center.toArray(),worst,totalPenetrating,groups};
  }
  let latest=null;
  const detailKeys=['indexDip','middleDip','indexPip','middlePip'];
  const detail={indexDip:0,middleDip:0,indexPip:0,middlePip:0};
  const bad=mm=>mm<-.001;
  function status(r,key){
    if(!r.groups[key].pad)return '끝마디 표본 없음';
    const {min,pad}=r.groups[key];
    if(bad(min.mm))return '관통';
    if(pad.mm>.75)return '미접촉';
    return '근접 접촉';
  }
  function update(){
    sampleGeometry();latest=measure();
    for(const k of ['Index','Middle']){
      const row=latest.groups[k];
      if(row.pad){
        const mk=markers.find(x=>x.id===k), p=V(...row.pad.point),
          radial=p.clone().sub(ctr).normalize(), target=radial.clone().multiplyScalar(R+.0004).add(ctr);
        mk.o.position.copy(p);mk.m.position.copy(target);const a=mk.line.geometry.attributes.position;
        a.setXYZ(0,...p.toArray());a.setXYZ(1,...target.toArray());a.needsUpdate=true;
        const local=radial.clone().applyQuaternion(baseball.quaternion.clone().invert());
        let best=null, mx=-Infinity;
        for(const s of seam){const d=local.x*s[0]+local.y*s[1]+local.z*s[2];if(d>mx){mx=d;best=s}}
        if(best)mk.nearestDot.position.copy(V(...best).applyQuaternion(baseball.quaternion).multiplyScalar(R+.001).add(ctr));
        const c=contacts.find(x=>x.id===k);
        Object.assign(c,{pad:p.toArray(),surfaceDirection:local.toArray(),nearestSeamDirection:best,gapMm:row.pad.mm,
          nearestSeamMm:Math.acos(Math.max(-1,Math.min(1,mx)))*R*1000,triangleMinGapMm:row.min.mm});
      }
    }
    point.visible=$('marks').checked&&!!latest.worst&&bad(latest.worst.mm);
    if(point.visible)point.position.fromArray(latest.worst.point);
    if($('fitAdvanced'))for(const k of detailKeys){const inpt=$('fit-'+k);if(inpt)inpt.value=detail[k]}
    if($('meshGap'))$('meshGap').textContent=['Index','Middle'].map(k=>{
      const x=latest.groups[k];return ko[k]+' '+status(latest,k)+' · 끝마디 '+x.pad.mm.toFixed(2)+' mm · 전체 '+x.min.mm.toFixed(2)+' mm'
    }).join(' / ')+' · 관통 삼각형 '+latest.totalPenetrating+'개';
  }
  function fit(){
    const old={...active}, oldDetail={...detail}, start=ctr.clone(), keys=['index','middle','thumb'];
    const score=(r,point)=>{
      const clear=Math.min(0,r.worst.mm-.003);
      let penalty=600*clear*clear;
      for(const k of ['Index','Middle'])penalty+=Math.pow(r.groups[k].pad.mm-.15,2);
      if(r.groups.Thumb.pad)penalty+=.035*Math.pow(Math.max(0,r.groups.Thumb.pad.mm-3),2);
      return penalty+15000*point.distanceToSquared(start)+.0001*keys.reduce((s,k)=>s+Math.pow(active[k]-old[k],2),0)+.0001*detailKeys.reduce((s,k)=>s+Math.pow(detail[k]-oldDetail[k],2),0);
    };
    const vars=[...keys,...detailKeys,'x','y','z'];
    const apply=(v,x)=> keys.includes(v)?active[v]=Math.min(65,Math.max(0,x)):detailKeys.includes(v)?detail[v]=Math.min(30,Math.max(-12,x)):ctr[v]=Math.min(contactCenter0[v]+.006,Math.max(contactCenter0[v]-.006,x));
    const get=v=>keys.includes(v)?active[v]:detailKeys.includes(v)?detail[v]:ctr[v];
    const calc=(geometry)=>{if(geometry){rotatePose();sampleGeometry()}return measure()};
    let opt=score(calc(true),ctr);
    for(let level=0;level<7;level++)for(let loop=0;loop<5;loop++){
      let change=false;
      for(const v of vars){
        const isF=keys.includes(v)||detailKeys.includes(v), x=get(v), step=(isF?6:.003)/2**level;
        let set=x;
        for(const n of [-1,1]){
          apply(v,x+n*step);const r=calc(isF), val=score(r,ctr);
          if(val<opt-1e-9){opt=val;set=get(v);change=true}
        }
        apply(v,set);if(isF){rotatePose();sampleGeometry()}
      }
      if(!change)break;
    }
    const done=calc(true);
    function good(c){return c.worst.mm>=0&&['Index','Middle'].every(k=>status(c,k)==='근접 접촉')}
    if(!good(done)){Object.assign(active,old);Object.assign(detail,oldDetail);ctr.copy(start);sync();return {ok:false,attempt:done,baseline:latest};}
    sync();return {ok:true,fit:latest};
  }
  function limitFinger(key, wanted, enabled) {
    const channel=detailKeys.includes(key)?detail:active;
    const from=channel[key];
    if(!Number.isFinite(wanted))return {limited:false};
    if(!enabled||from===wanted){channel[key]=wanted;return {limited:false};}
    const clearance=value=>{channel[key]=value;rotatePose();sampleGeometry();return measure(ctr).worst.mm};
    const target=clearance(wanted);
    if(target>=0)return {limited:false};
    const original=clearance(from);
    if(original<0){
      // An imported or deliberately edited invalid pose is not silently "fixed."
      // Allow an improving move, otherwise keep its current position.
      if(target>original)channel[key]=wanted;
      else channel[key]=from;
      return {limited:channel[key]!==wanted};
    }
    let lo=0,hi=1;
    for(let i=0;i<13;i++){
      const m=(lo+hi)/2;
      if(clearance(from+(wanted-from)*m)>=.001)lo=m;else hi=m;
    }
    channel[key]=from+(wanted-from)*lo;
    return {limited:true};
  }
  const contactCenter0=ctr.clone();
  if($('fitAdvanced')){
    for(const k of detailKeys){
      const label=document.createElement('label');
      label.textContent=(k.startsWith('index')?'검지':'중지')+' '+(k.endsWith('Dip')?'끝 관절':'가운데 관절')+' (°) ';
      const input=document.createElement('input');Object.assign(input,{id:'fit-'+k,type:'number',min:-12,max:30,step:'any',value:0});
      input.addEventListener('input',()=>{const n=input.valueAsNumber;if(Number.isFinite(n)&&n>=-12&&n<=30){const r=limitFinger(k,n,$('guardFinger').checked);refresh();$('fingerGuardStatus').textContent=r.limited?'공 표면에서 굽힘을 멈췄어.':' ';}});
      label.append(input);$('fitAdvanced').append(label);
    }
  }
  if($('fitContact'))$('fitContact').onclick=()=>{
    const r=fit();
    $('meshResult').textContent=r.ok?'맞췄어: 검지·중지 끝마디 0.75 mm 이내, 손 메시 관통 없음.':
      '이 자세에서 관통 없는 맞춤을 찾지 못했어. 기존 자세를 유지했어.';
  };
  return {update,read:()=>latest,fit,limitFinger,detail:()=>({...detail}),bend:(kind,segment)=>detail[kind.toLowerCase()+(segment===2?'Pip':segment===3?'Dip':'')]||0,center:{start:contactCenter0.clone(),reset:()=>{ctr.copy(contactCenter0);for(const k of detailKeys)detail[k]=0},restore:d=>{
    for(const k of detailKeys){const v=d?.contactFitBends?.[k];detail[k]=Number.isFinite(v)&&v>=-12&&v<=30?v:0}
    const a=d?.ballCenterHandM;
    if(!Array.isArray(a)||a.length!==3||a.some((v,i)=>!Number.isFinite(v)||Math.abs(v-contactCenter0.getComponent(i))>.006001)){ctr.copy(contactCenter0);return}
    ctr.fromArray(a);
  }}};
})();
