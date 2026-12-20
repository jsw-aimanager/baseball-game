// Offline regression check of captured release frames, not a browser replay.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const cases=JSON.parse(readFileSync(new URL('./hand-traces.json',import.meta.url)))
function physics(path,digest){
 const raw=readFileSync(path)
 assert.equal(createHash('sha256').update(raw).digest('hex'),digest)
 const html=raw.toString(),start=html.indexOf('/* Experimental seam-response model v4.')
 assert.ok(start>=0)
 const w={}
 new Function('window',html.slice(start).split('</script>')[0])(w)
 return w.BallPhysics
}
const q=physics(process.argv[2],'17241af5ef2da9c4fda0290979dec7f92c9c33b3443872059daa7a9b3f29ba98')
const h=physics(process.argv[3],'cb3db6f85d41ca01c851a9aeef76fbe2a0d6eb8b5527bb10a00b4945008917ab')
function check(r,l,sign=1){
 const error=Math.hypot(...l.map((x,i)=>x-(i?sign:-sign)*r[i]))
 assert.ok(error<1e-9,String(error))
 return error
}
for(const key of ['q','h','pitch']){
 const {R,L}=cases[key]
 assert.equal(R.time,L.time)
 for(const s of [R,L])assert.equal(s.gap,0)
 check(R.position,L.position)
 check(R.velocity,L.velocity)
 check(R.spin,L.spin,-1)
 const [r,l]=[R,L].map(s=>(key==='q'?q:h).forces(s.velocity,[0,0,0,1],{
   wind:[0,0,0],angularVelocity:s.spin,drag:.34,seamOn:false,seam:0,gravity:9.80665,aeroModel:'D'
 }))
 const errors=['drag','magnus','gravity','seam','total'].map(k=>check(r[k],l[k]))
 console.log(key,'max force error (N)',Math.max(...errors))
}

