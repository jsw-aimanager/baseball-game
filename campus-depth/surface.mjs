// SI. Turf/hard are original game assumptions. The other responses are
// provisional design values. Rate and gain scale the licensed game foley.
export const surfaces={
 turf:{e:.48,mu:.32,rolling:1.8,rate:1.7,gain:1,step:1},
 clay:{e:.52,mu:.43,rolling:2.35,rate:1.28,gain:.86,step:.88},
 concrete:{e:.71,mu:.29,rolling:.92,rate:2.12,gain:1.18,step:1.24},
 pad:{e:.36,mu:.43,rolling:2,rate:.91,gain:.86,step:1},
 net:{e:.10,mu:.48,rolling:3,rate:.67,gain:.42,step:1},
 track:{e:.53,mu:.45,rolling:1.55,rate:1.45,gain:.94,step:1.09},
 hard:{e:.62,mu:.25,rolling:1,rate:1.92,gain:1,step:1}
}
export function floorAt(layers,x,z){
 for(let i=layers.length-1;i>=0;i--){
   const [cx,cz,a,b,id,top,arc]=layers[i]
   if(arc){
     const dx=x-cx,dz=z-cz,r=Math.hypot(dx,dz)
     const t=(Math.atan2(-dz,dx)-arc[0]+4*Math.PI)%(2*Math.PI)
     if(r>=a&&r<=b&&t<=arc[1])return layers[i]
   }else if(Math.abs(x-cx)<=a&&Math.abs(z-cz)<=b)return layers[i]
 }
 return [0,0,0,0,'turf',0]
}
// Sweep point against box + sphere. Each interval has a fixed closest
// feature, so squared distance is quadratic. A slab alone is not a hit.
export function sweep(a,b,box,r){
 const d=[],p=[],ts=[0,1]
 let near=0,far=1
 for(let k=0;k<3;k++){
   const w=box[k+3],x=p[k]=a[k]-box[k],v=d[k]=b[k]-a[k]
   if(Math.abs(v)<1e-12){if(Math.abs(x)>w+r)return;continue}
   const start=(-w-x)/v,end=(w-x)/v,dr=r/Math.abs(v)
   near=Math.max(near,Math.min(start,end)-dr)
   far=Math.min(far,Math.max(start,end)+dr)
   if(far<near)return
   if(start>0&&start<1)ts.push(start)
   if(end>0&&end<1)ts.push(end)
 }
 ts.sort((a,b)=>a-b)
 for(let i=1;i<ts.length;i++){
   const lo=ts[i-1],hi=ts[i],mid=(lo+hi)/2
   if(hi<near||lo>far||hi===lo)continue
   let A=0,B=0,C=-r*r
   const offset=[0,0,0],speed=[0,0,0]
   for(let k=0;k<3;k++){
     const m=p[k]+mid*d[k],w=box[k+3]
     if(Math.abs(m)<=w)continue
     const v=speed[k]=d[k],u=offset[k]=p[k]-Math.sign(m)*w
     A+=v*v;B+=u*v;C+=u*u
   }
   if(!A||B*B<A*C)continue
   const t=Math.max(0,(-B-Math.sqrt(Math.max(0,B*B-A*C)))/A)
   if(t<lo-1e-9||t>hi+1e-9||B+A*t>=-1e-13)continue
   const v=offset.map((u,k)=>u+t*speed[k]),l=Math.hypot(...v)
   if(l<1e-10)continue
   const normal=v.map(u=>u/l),axis=v.map(Math.abs).indexOf(Math.max(...v.map(Math.abs)))
   return {t,normal,axis}
 }
}
// Serialise exactly this kernel into both live and predictive workers.
export function outdoor(code,boxes,layers,origin){
 const data=JSON.stringify({boxes,layers,origin,surfaces})
 const prelude='const campus='+data+';'+sweep.toString()+';'+floorAt.toString()+';'+
 'const floor=p=>floorAt(campus.layers,campus.origin[0]+campus.origin[2]*p[0],campus.origin[1]+campus.origin[2]*p[2]);'
 function edit(from,to){
   const updated=code.replace(from,to)
   if(updated===code)throw Error('환경 접촉 연결 실패 '+String(from).slice(0,36))
   code=updated
 }
 edit(/const planes=\[\[1,1,C.R,.*?;/,prelude)
 code=code.replace('support=x.p[1]<=C.R+1e-10&&','support=(src.phase==="rolling"||src.phase==="sliding"||x.p[1]<=floor(x.p)[5]+C.R+1e-10)&&')
 edit(/for\(const plane of planes[^\n]*\n[\s\S]*?if\(touch.length\)y=first/, `
   const ground=floor(y.p)
   let level=ground[5]+C.R
   if(p.lane){
     const u=y.p[2]+p.lane,r=Math.hypot(y.p[0],u-.4572)
     level=Math.max(level,C.R+Math.max(.1016,Math.min(.254,.254-(u-.1524)/12))*Math.max(0,Math.min(1,(2.7432-r)/1.2192)))
   }
   if(support)y.p[1]=level
   if(!support&&y.p[1]<=level&&y.v[1]<0){
     let lo=0,hi=left
     if(x.p[1]<=level&&x.v[1]<=0)hi=0
     else for(let j=0;j<20;j++){const mid=(lo+hi)/2;if(fly(mid).p[1]>level)lo=mid;else hi=mid}
     const atImpact=floor(fly(hi).p)
     const material=atImpact[5]===ground[5]?atImpact[4]:ground[4]
     first=hi;touch.push([1,1,level,'ground',material,[0,1,0]])
   }
   for(const box of campus.boxes){
     if(Math.abs(x.p[0]-box[0])>box[3]+C.R+Math.abs(y.p[0]-x.p[0])||Math.abs(x.p[2]-box[2])>box[5]+C.R+Math.abs(y.p[2]-x.p[2]))continue
     const hit=sweep(x.p,y.p,box,C.R)
     if(!hit||hit.t*left>first+1e-10)continue
     const {t,normal,axis:k}=hit
     if(t*left<first-1e-10){touch=[];first=t*left}
     touch.push([k,Math.sign(normal[k]),x.p[k]+t*(y.p[k]-x.p[k]),box[6]==='net'?'ceiling':'wall',box[6],normal])
   }
   if(touch.length)y=first`)
 edit('p.profile?.ground??materials.ground','p.profile?.ground??campus.surfaces[ground[4]]')
 edit(/for\(const \[k,n,b,type\] of touch\)\{[\s\S]*?if\(y.v\[k\]\*n>=0\)continue;/,`for(const [k,n,b,type,surface,normal] of touch){
    const m=p.profile?.[type]??campus.surfaces[surface]
    if(y.v.reduce((s,v,i)=>s+v*normal[i],0)>=0)continue;`)
 edit('events.push({type,at:y.t','events.push({type,surface,normal,at:y.t')
 code=code.replace(/blob.position.set\(dayPoint.x,(ground17\+\.005|\.008),dayPoint.z\)/,'blob.position.set(dayPoint.x,Math.max($1,Lab.floor([dayPoint.x,0,dayPoint.z])[5]+.006),dayPoint.z)')
 edit('shade085.position.set(ball.p.x,.009,ball.p.z)','shade085.position.set(ball.p.x,Lab.floor([ball.p.x,0,ball.p.z])[5]+.009,ball.p.z)')
 edit('return {sample,step,materials,ball,dt}', 'return {sample,step,materials,ball,dt,surfaces:campus.surfaces,floor}')
 edit("if(ev.type==='ground'&&ev.incoming[1]<-.8)playFoley('ground',Math.min(.8,-ev.incoming[1]/12),1.7)",`const m=Lab.surfaces[ev.surface],impact=-ev.incoming.reduce((s,v,i)=>s+v*ev.normal[i],0);if(impact>.8)playFoley('ground',m.gain*Math.min(.8,impact/12),m.rate)`)
 edit('Math.min(1,velocity.length()/3+.15));foot.audioDown','Math.min(1,velocity.length()/3+.15),Lab.surfaces[Lab.floor([foot.p.x,0,foot.p.z])[4]].step);foot.audioDown')
 return code
}

