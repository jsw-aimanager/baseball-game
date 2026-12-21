import assert from 'node:assert/strict'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {sweep,surfaces,outdoor} from './surface.mjs'
const R=.0366
const net=[0,1,0,.005,.02,.02,'net']
const corner=[0,1,0,.02,.02,.02,'pad']
// Pin the two old failure modes against the unchanged Field source.
const old=fs.readFileSync(new URL('../campus-field/runtime.js',import.meta.url),'utf8')
const prior=new Function(old.slice(old.indexOf('function contacts('),old.indexOf('function adapt('))+';return contacts')()
assert.equal(prior([[...net.slice(0,6),true]],[-.042,1,0],[.045,1,0],R).length,1)
assert.equal(prior([[...corner.slice(0,6),false]],[-.07,1.09,0],[0,1.05,0],R)[1][0],0)
// Straight path, 43.5 m/s. Subdivision should preserve time of contact.
for(const width of [.003,.005,.03]){
 for(const parts of [1,2,4,8]){
  const point=i=>[-.075+.087*i/parts,1,0]
  let first
  for(let i=0;i<parts;i++){
   const hit=sweep(point(i),point(i+1),[0,1,0,width,.02,.02,'net'],R)
   if(hit){first=(i+hit.t)/parts;break}
  }
  assert.ok(Math.abs(first-(.075-width-R)/.087)<1e-8)
 }
}
assert.equal(sweep([-.042,1,0],[.045,1,0],net,R).axis,0)
assert.equal(sweep([-.07,1.09,0],[0,1.05,0],corner,R).axis,1)
assert.equal(sweep([-.07,1.05,.05],[.07,1.05,.05],corner,R),undefined)
const edge=sweep([-.07,1.04,0],[0,1.04,0],corner,R)
assert.ok(edge.normal[0]<0&&edge.normal[1]>0)
const init=(p,v)=>({t:0,p,v,w:[0,0,0],q:[0,0,0,1],distance:0,phase:'flight'})
const air={wind:[0,0,0],gravity:9.80665,aeroModel:'D',drag:.34,seamOn:false,seam:0,spinDecay:true}
for(const [path,digest] of [[process.argv[2],'17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98'],[process.argv[3],'cb3db6f85d41ca01c851a9aeef76fbe2a0d6eb8b5527bb10a00b4945008917ab']]){
 const html=fs.readFileSync(path,'utf8')
 assert.equal(createHash('sha256').update(html).digest('hex'),digest)
 const script=key=>html.slice(html.indexOf(key)).split('</script>')[0]
 const w={}
 new Function('window',script('/* Experimental seam-response model v4.')+script('<script id="sphere-hf">').split('>').slice(1).join('>'))(w)
 const code=html.slice(html.indexOf('<script type="module">'))
 const lab=s=>new Function('P','C',s.slice(s.indexOf('function labKernel(')).split('const Lab=window.CatchLab')[0]+';return labKernel(P,C)')(w.BallPhysics,w.SphereContact)
 const native=lab(code)
 // Same elevation on both sides. First contact can precede the seam.
 for(const direction of [-1,1])for(const ms of [.5,1.5]){
  const layers=[[-5,0,5,10,'clay',0],[5,0,5,10,'turf',0]]
  const expected=direction*(ms-1)<0?'clay':'turf'
  const candidate=outdoor(code,[],layers,[0,0,1])
  const definition=candidate.slice(candidate.indexOf('function labKernel(')).split('const Lab=window.CatchLab')[0]
  const cloned=new Function(definition+';return labKernel')().toString()
  const prediction=new Function('P','C','return ('+cloned+')(P,C)')(w.BallPhysics,w.SphereContact)
  const fixture=()=>init([-.0435*direction,R+.01*ms,0],[43.5*direction,-10,0])
  const still={...air,airOff:true}
  const before=lab(candidate).step(fixture(),still)
  const control=lab(outdoor(code,[],[[0,0,10,10,expected,0]],[0,0,1])).step(fixture(),still)
  const ev=before.events[0]
  console.log('boundary',direction,ms,ev.at,ev.surface,ev.outgoing[1],expected)
  assert.equal(ev.surface,expected)
  assert.deepEqual(before,prediction.step(fixture(),still))
  assert.deepEqual(ev.outgoing,control.events[0].outgoing)
  const audio=candidate.match(/const m=Lab\.surfaces\[ev\.surface\].*?m\.rate\)/)[0]
  const calls=[]
  new Function('Lab','ev','playFoley',audio)(lab(candidate),ev,(...a)=>calls.push(a))
  assert.equal(calls.length,1)
  assert.equal(calls[0][2],surfaces[expected].rate)
 }
 for(const id of ['turf','clay','concrete','track']){
  const candidate=outdoor(code,[net],[[0,0,100,100,id,0]],[0,0,1])
  const live=lab(candidate)
  const definition=candidate.slice(candidate.indexOf('function labKernel(')).split('const Lab=window.CatchLab')[0]
  const serialized=new Function(definition+';return labKernel')().toString()
  const predict=new Function('P','C','return ('+serialized+')(P,C)')(w.BallPhysics,w.SphereContact)
  let drop=init([1,1+R,0],[0,0,0]),mirror=structuredClone(drop),peak=0,impacts=0
  for(let j=0;j<550;j++){
   drop=live.step(drop,air);mirror=predict.step(mirror,air)
   assert.deepEqual(drop,mirror)
   impacts+=drop.events.length
   if(impacts)peak=Math.max(peak,drop.p[1]-R)
  }
  assert.ok(impacts>0&&peak>0)
  let roll=init([0,R,0],[5,0,0]);roll.w=[0,0,-5/R]
  for(let j=0;j<1000;j++)roll=live.step(roll,air)
  console.log(id,'drop peak m',peak.toFixed(3),'2s roll m',roll.p[0].toFixed(3))
  let a=init([1,1.8,0],[0,1,-36]),b=structuredClone(a)
  a.w=b.w=[150,23,30]
  for(let j=0;j<200;j++){a=native.step(a,air);b=live.step(b,air);assert.deepEqual(a,b)}
 }
 for(const id of ['hard','pad','net']){
  const test=lab(outdoor(code,[[...net.slice(0,6),id]],[],[0,0,1]))
  const x=test.step(init([-.042,1,0],[43.5,0,0]),{...air,airOff:true})
  assert.equal(x.events.length,1);assert.equal(x.events[0].surface,id);assert.ok(x.v[0]<0)
  console.log(id,'bounce m/s',x.v[0].toFixed(3))
 }
}
