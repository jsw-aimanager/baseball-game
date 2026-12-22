// Compare trusted, version-pinned local sources only.
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import assert from 'node:assert/strict'
import {catchAir,penAir} from './flight.mjs'
for(const [name,src,kernel] of [
 ['Q',process.argv[2],catchAir],
 ['H29',new URL('../bullpen-pitching/Bullpen-0.1.3.1-L9H29-3D.html',import.meta.url),penAir]
]){
 const html=readFileSync(src,'utf8')
 const points=JSON.parse(html.split('window.OLB3SeamData=')[1].split(';window.')[0]).points
 const context={OLB3ForceSamples:points}
 runInNewContext(html.split('/* Experimental seam-response model v4.')[1].split('\n').slice(1).join('\n').split('</script>')[0].split('if(typeof document')[0],context)
 for(const vx of [0,3]){
   const params={preset:'four',phase:180,drag:.34,seam:.07,seamOn:true,aeroModel:'D',spinDecay:true,angularVelocity:[157,0,0]}
   function flight(P){
     let s={t:0,p:[0,1.65,0],v:[vx,1.7,-27.72],q:P.initial(params),distance:0}
     for(let i=0;i<360;i++)s=P.flightStep(s,.002,params)
     return s
   }
   const result=flight(kernel)
   assert.equal(JSON.stringify(result),JSON.stringify(flight(context.BallPhysics)))
   console.log(name,vx,result.p)
 }
}
