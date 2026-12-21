import * as T from '../game/v05-release/vendor/three.module.js'
import {fitBack} from './kit.js'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const source=readFileSync(process.argv[2],'utf8')
assert.equal(createHash('sha256').update(source).digest('hex'),'cb3db6f85d41ca01c851a9aeef76fbe2a0d6eb8b5527bb10a00b4945008917ab')
const raw=source.slice(source.indexOf('  const g=h.visualGlove;'),source.indexOf('  g.userData.fold7(.91,0);'))
function create(code){
 const g=new T.Group(),p=new T.Object3D()
 g.add(p)
 new Function('T','h',code)(T,{visualGlove:g,visiblePocket:p})
 return g
}
const a=create(raw),b=create(fitBack(raw))
assert.equal(a.userData.seat6.length,1152)
assert.equal(a.userData.rim6.length,65)
const panel=g=>g.children.find(m=>m.geometry?.attributes.uv?.count===25*45)
assert.ok(panel(b)&&!panel(a))
function innerZ(g){
 const pads=g.children.filter(o=>o.geometry?.type==='SphereGeometry'&&o.position.x===0)
 assert.equal(pads.length,2)
 return Math.min(...pads.map(o=>{
  const p=o.geometry.attributes.position
  return Math.min(...Array.from({length:p.count},(_,k)=>o.position.z+p.getZ(k)*o.scale.z))
 }))
}
assert.ok(innerZ(a)<.037&&innerZ(b)>.03999)
console.log('cuff minimum z, before/after',innerZ(a),innerZ(b))
const innerZb=innerZ(b)
for(let i=0;i<=100;i++){

 for(const g of [a,b])g.userData.fold7(i/100,1)
 assert.ok(b.userData.seat6.every(t=>[t.a,t.b,t.c].every(p=>p.z<innerZb)))
 const data=g=>JSON.stringify([g.userData.seat6,g.userData.rim6,g.getObjectByName('tip5').position,g.children[0].matrix.elements])
 assert.equal(data(a)===data(b),true)
}
console.log('101 folds match: 1152 seat triangles, 65 rim samples, tip and local pocket transform')

