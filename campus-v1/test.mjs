import assert from 'node:assert/strict'
import {game} from './play.js'
const sites=[{x:0,z:33,len:16,kind:'catch'},{x:0,z:-11,len:19.3,kind:'pitch'}]
const solids=[{x:0,y:3,z:-32,a:7.5,b:3,c:.03,soft:true}]
const {p,step,action,release,pickup}=game(sites,solids)
function run(n,...keys){const set=new Set(keys);while(n--)step(set)}
for(const s of sites){
 action();assert.equal(p.site,s);release()
 run(890);assert(p.ball?.back);p.reach=.48;run(240)
 console.log(s.kind,p.caught,p.ball?.state.p)
 assert(p.held)
 p.low=true;run(2);assert(p.eye<1)
 if(s.kind==='catch')run(600,'KeyW','Space')
 else action()
 assert.equal(p.eye,1.65);assert(!p.site)
 if(s.kind==='catch')run(2600,'KeyW','Space')
}
action();p.yaw=.12;release();action();run(2500)
assert(p.ball?.loose&&p.ball.dead)
assert(p.ball.state.p[2]>-32)
console.log('miss',p.ball.state.p)
;[p.x,,p.z]=p.ball.state.p;p.z+=.8;pickup();assert(p.held)

