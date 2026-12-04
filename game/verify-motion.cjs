const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch({args:['--no-sandbox','--disable-webgl'],executablePath:'/usr/bin/chromium'});
try{const p=await b.newPage({offline:true,viewport:{width:1280,height:800}});await p.setContent(fs.readFileSync(path.join(__dirname,'캐치볼-0.2.html'),'utf8'));
await p.waitForFunction(()=>queue.length===3);await p.locator('button').click();
const m=await p.evaluate(()=>{
 const start=performance.now();releaseAt=start;released=true;
 function reset(){motion.splice(0,motion.length,{t:start,x:0,z:0,vx:0,vz:0});keys.clear()}
 function keyEvent(code,type,t){const e=new KeyboardEvent(type,{code});Object.defineProperty(e,'timeStamp',{value:t});dispatchEvent(e)}
 function collision(){return crossing(start+2000)}
 reset();const stationary=collision();const values=[];
 for(const code of ['KeyW','KeyS']){reset();keyEvent(code,'keydown',start);values.push(collision().arrival)}
 reset();keyEvent('KeyW','keydown',start);keyEvent('KeyD','keydown',start);
 const diag=feet(start+100);const moving=collision();
 const sliced=[];for(const step of [8.33,90,450]){for(let t=start;t<start+2000;t+=step){const hit=crossing(t);if(hit){sliced.push(hit.arrival);break}}}
 const residual=moving.contact[2]-feet(start+moving.arrival*1000).z;
 keyEvent('KeyW','keyup',start+100);keyEvent('KeyD','keyup',start+100);
 const stopped=feet(start+200);
 reset();keyEvent('KeyA','keydown',start);dispatchEvent(new Event('blur'));const blurred=motion.at(-1);
 const fovs=[];reset();for(const value of [30,45,65,75]){fov.value=value;fov.dispatchEvent(new Event('input'));body=0;bodyZ=0;move({clientX:730,clientY:440,timeStamp:start});const xy=project(hand.x,hand.y,0);fovs.push([xy[0],xy[1],collision().arrival])}
 return {stationary:stationary.arrival,values,diag,stopped,blurred,sliced,residual,fovs};
});console.log(m);assert(m.values[0]<m.stationary&&m.values[1]>m.stationary);assert(Math.abs(m.residual)<1e-6);assert(Math.max(...m.sliced)-Math.min(...m.sliced)<1e-8);
assert(Math.abs(Math.hypot(m.diag.x,m.diag.z)-.155)<1e-7);assert.deepEqual(m.stopped,m.diag);assert(!m.blurred.vx&&!m.blurred.vz);for(const [x,y,t] of m.fovs){assert(Math.abs(x-730)<.01&&Math.abs(y-440)<.01&&t===m.stationary)}
// Each step is one late or on-time display frame. Both miss and return terminal states re-enter the normal refill path.
await p.waitForFunction(()=>queue.length===3);
const delays=await p.evaluate(()=>{
 window.requestAnimationFrame=()=>0;const t=performance.now();lastAiRelease=t;const gaps=[];
 let last=t;for(const [state,jitter] of [['finish',0],['miss',740],['finish',51]]){
 stage=state;nextAt=last+1100;frame(nextAt);frame(last+4999);
 if(lastAiRelease!==last)throw Error('early');
 frame(last+5000+jitter);gaps.push(lastAiRelease-last);last=lastAiRelease;
 }return gaps});console.log({releaseGapsMs:delays});assert.deepEqual(delays,[5000,5740,5051]);
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
