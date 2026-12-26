// node markers.mjs [trusted frozen D02 index.html] > measurement.json
import {readFileSync} from 'node:fs'
const extract=html=>{
const D=JSON.parse(html.match(/const D=.*/)[0].slice(8).split(',seams=')[0])
const math=html.split('\n').filter(l=>/^  (const (scale|dot|unit|cross|length)=|function (multiply|rotation|advance|unitQuaternion)\()/.test(l)).join('\n')
const lab=html.slice(html.indexOf('function laboratory'),html.indexOf('function render(L'))
const sim=Function('D',math+'\n'+lab+'\nreturn laboratory(D,{cross,advance})')(D)
return {D,sim}
}

function measure(html,archives,effort){
 const {sim,D}=extract(html),{dot,cross,sub,add,mul,norm,unit,turn}=sim
 const names=['Index','Middle'],assert=(ok,msg)=>{if(!ok)throw Error(msg)}
 // Distal-only mesh vertices nearest homologous lateral offsets in the bind axes.
 const markers=[3,6].map(i=>{
   const target=add(D.b[i][3],[.006,.018,.005])
   const [j]=D.v.map(([p,w],j)=>[j,w.some(([b,f])=>b===i&&f===1)?norm(sub(p,target)):Infinity]).sort((a,b)=>a[1]-b[1])[0]
   assert(D.v[j][1].some(([b,f])=>b===i&&f===1),'weight')
   return {finger:D.b[i][0],bone:i,j,local_m:sub(D.v[j][0],D.b[i][3])}
 })
 const axis=unit(effort.result.axis),X=unit(cross([0,1,0],axis)),Y=cross(axis,X)
 const project=p=>[dot(p,X),dot(p,Y)]
 function smooth(a){
  // Digital 4th order Butterworth, odd extension 15 samples, steady initial state, forward/backward
  const n=15,k=Math.tan(Math.PI*180/2000)
  let b=[...a.slice(1,n+1).reverse().map(v=>2*a[0]-v),...a,...a.slice(-n-1,-1).reverse().map(v=>2*a.at(-1)-v)]
  for(let pass=0;pass<2;pass++){
   for(const angle of [Math.PI/8,3*Math.PI/8]){
    const h=2*k*Math.cos(angle),d=1+h+k*k
    let u=b[0],v=u,p=u,q=u
    b=b.map(x=>{const y=(k*k*(x+2*u+v)-2*(k*k-1)*p-(1-h+k*k)*q)/d;v=u;u=x;q=p;p=y;return y})
   }
   b.reverse()
  }
  return b.slice(n,-n)
 }
 assert(smooth(Array(36).fill(1)).every(x=>Math.abs(x-1)<1e-12),'DC')
 const filter=a=>{const x=smooth(a.map(v=>v[0])),y=smooth(a.map(v=>v[1]));return x.map((v,i)=>[v,y[i]])}
 const rate=(a,i)=>{const [x,y]=a[i],[u,v]=a[i+1];return Math.atan2(x*v-y*u,x*u+y*v)*2000}
 const raw=[],summary=[]
 for(const archive of archives){
  const dt=archive.dt,{rows,release,o}=sim.run({},dt),e=rows.indexOf(release),start=e-Math.round(.008/dt),stride=Math.round(.0005/dt)
  const ms=i=>+(1000*(i-e)*dt).toFixed(6)
  const trace=rows.slice(start,e).flatMap(x=>x.contacts.map(c=>[x.t,c.id,c.gap,c.N,sub(c.ballPoint,x.p),c.ft,c.tau]))
  assert(archive.windows[0].end===release.t && trace.length===archive.trace.length,'release/trace')
  const maxErr=(a,b)=>{b=b.flat(3);return Math.max(...a.flat(3).map((x,i)=>typeof x==='number'?Math.abs(x-b[i]):+(x!==b[i])))}
  const residual=maxErr(trace,archive.trace)
  assert(residual<1e-11,'trace '+residual)
  let terminal=null
  if(dt===effort.result.dt){
   terminal=maxErr([release.p,release.v,release.w],[effort.result.position_m,effort.result.v_mps,effort.result.omegaRad_s])
   assert(terminal<1e-11,'terminal')
  }
  const spans=id=>{
   const groups=[]
   rows.forEach((x,i)=>{if(x.contacts.some(c=>c.id===id)){
    if(groups.at(-1)?.[1]===i)groups.at(-1)[1]++;else groups.push([i,i+1])
   }})
   return groups.map(([a,b])=>({on:ms(a),last:ms(b-1),off:ms(b)}))
  }
  const events=Object.fromEntries(['Thumb',...names].map(id=>[id,spans(id)]))
  const first=Math.min(e-10*2*stride,...Object.values(events).map(g=>e+Math.round(g.at(-1).off/1000/dt)-stride))
  const series=rows.slice(first,e+15*stride+1).map((x,k)=>{
   const h=sim.hand(x.t,o)
   return [x.t,ms(first+k),x.p,x.q,x.w,...markers.map(m=>h.verts[m.j]),x.contacts.map(c=>[c.id,c.gap,c.gap-o.skin,c.N,c.slip,c.stick])]
  })
  const frames=Array.from({length:36},(_,i)=>series[e-first+(i-20)*stride])
  const inv=release.q.map((x,i)=>i===3?x:-x)
  const diags=[X,Y].map(d=>filter(frames.map(f=>project(turn(f[3],turn(inv,d))))))
  const optical=names.map((_,j)=>filter(frames.map(f=>project(sub(f[5+j],f[2])))))
  const movie=Array.from({length:16},(_,k)=>{
   const i=k+4,b=(rate(diags[0],i)+rate(diags[1],i))/2
   return [frames[i][1],b,...optical.map(a=>rate(a,i))]
  })
  const fingers=names.map((id,j)=>{
   let path=0,ghost=0,loaded=0,absLoaded=0,signed=0,absolute=0,imp=0,gimp=0
   for(let i=start;i<e;i++){
    const c=rows[i].contacts.find(c=>c.id===id),f=movie[Math.floor((i-start)/stride)],ds=37*(f[2+j]-f[1])*dt
    signed+=ds;absolute+=Math.abs(ds)
    if(!c)continue
    loaded+=ds;absLoaded+=Math.abs(ds);path+=c.slip*dt*1000;imp+=dt*c.N
    if(c.gap>0){ghost+=c.slip*dt*1000;gimp+=dt*c.N}
   }
   if(terminal!==null)assert(Math.abs(path-effort.result.fingers[id].last8ms.relativePath_mm)<1e-10,'path')
   return {id,signed,absolute,loaded,absLoaded,path,ghost,offAbsolute:absolute-absLoaded,absoluteMinusPath:absolute-path,positiveGapImpulseShare:gimp/imp,minProjectedRadius_mm:1000*Math.min(...optical[j].map(v=>Math.hypot(...v)))}
  })
  summary.push({dt,release:release.t,speed_kmh:3.6*norm(release.v),events,residual,terminal,traceLength:trace.length,fingers})
  raw.push({dt,series,movie})
 }
 return {summary,raw,axis,markers}
}

const read=p=>readFileSync(new URL(p,import.meta.url),'utf8')
const result=measure(process.argv[2]?readFileSync(process.argv[2],'utf8'):read('../../../dynamics/index.html'),...['capacity','effort'].map(k=>JSON.parse(read('../../support3d07/'+k+'.json'))))
console.log(JSON.stringify(result))
