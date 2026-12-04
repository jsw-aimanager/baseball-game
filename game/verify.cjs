const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const {chromium}=require('playwright');
const ctx=vm.createContext({});
function load(file,target){
 const html=fs.readFileSync(path.join(__dirname,file),'utf8');
 for(const id of ['physics','model'])vm.runInContext(html.split('<script id="'+id+'">')[1].split('</script>')[0],target);
}
load('캐치볼-0.1.1.html',ctx);
const legacy=vm.createContext({});load('캐치볼.html',legacy);
const shifts=[];
for(let i=0;i<12;i++){
 const seed=427, calm=ctx.pitchConditions(seed,i,false),windy=ctx.pitchConditions(seed,i);
 const {wind,...release}=windy,{wind:zero,...calmRelease}=calm;
 assert.deepEqual(release,calmRelease);assert.equal(JSON.stringify(release),JSON.stringify(legacy.release(seed+i)));
 const still=ctx.prepare(calm),prior=legacy.prepare(legacy.release(seed+i));
 assert.deepEqual([...still.xyz],[...prior.xyz]);assert.equal(still.arrival,prior.arrival);
 const flight=ctx.prepare(windy),repeat=ctx.prepare(ctx.pitchConditions(seed,i));
 assert.deepEqual(flight.xyz,repeat.xyz);
 for(const hz of [30,120])for(let t=0;t<.5;t+=1/hz)ctx.position(flight,t);
 assert.deepEqual(ctx.position(flight,.5),ctx.position(repeat,.5));
 shifts.push(Math.hypot(flight.contact[0]-still.contact[0],flight.contact[1]-still.contact[1])*100);
 if(i===0){
 const dx=[-.35,.35].map(x=>(ctx.prepare({...calm,wind:[x,0,0]}).contact[0]-still.contact[0])*100);
 assert(dx[0]<0&&dx[1]>0);console.log({crosswindCm:dx});
 const v=[1,2,-21],q=ctx.BallPhysics.initial(windy);
 assert.deepEqual(ctx.BallPhysics.forces(v,q,windy),ctx.BallPhysics.forces(v.map((n,j)=>n-wind[j]),q,calm));
 }
}
console.log({meanCm:shifts.reduce((a,b)=>a+b)/shifts.length,maxCm:Math.max(...shifts)});
const p=ctx.release(427),f=ctx.prepare(p);
assert.deepEqual(f.xyz,ctx.prepare(ctx.release(427)).xyz);
for(const [key,delta] of Object.entries({rx:.01,ry:.01,extension:.01,yaw:.1,pitch:.1,speed:.1,rpm:5,axis:2,gyro:2,phase:10,drag:.01,seam:.02})){
 const moved=ctx.prepare({...p,[key]:p[key]+delta});assert(Math.hypot(...moved.contact.map((v,i)=>v-f.contact[i]))>1e-9,key);
}
for(const pressure of [0,1]){let on=0;for(let i=0;i<24;i++){const f=ctx.prepare(ctx.release(i*1234567,pressure));on+=Math.hypot(f.contact[0],f.contact[1]-1.45)<.2}assert(on>0&&on<24);console.log({pressure,on})}
(async()=>{const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox']});try{
const page=await browser.newPage({offline:true,viewport:{width:1280,height:800}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.setContent(fs.readFileSync(path.join(__dirname,'캐치볼-0.1.1.html'),'utf8'));await page.waitForFunction(()=>queue.length===3);await page.locator('button').click();
for(const [offset,miss,expected] of [[-.055,0,'캐치!'],[-.22,0,'너무 일러요'],[.045,0,'늦었어요'],[-.04,.5,'위치가 빗나갔어요']]){
 await page.waitForFunction(()=>active&&!result&&(performance.now()-releaseAt)<0);
 const before=await page.evaluate(()=>JSON.stringify([active.p,active.contact,active.arrival]));
 await page.evaluate(([offset,miss])=>{const eventTime=releaseAt+1000*(active.arrival+offset);
 const x=w*(.5+(active.contact[0]+miss)/1.9),y=h*(.5-(active.contact[1]-1.53)/1.55);
 const event=new PointerEvent('pointerdown',{clientX:x,clientY:y,button:0});Object.defineProperty(event,'timeStamp',{value:eventTime});canvas.dispatchEvent(event);
 // Suppress animation across the crossing to exercise the same event/RAF path.
 const stop=releaseAt+1000*(active.arrival+.16);while(performance.now()<stop){}
 },[offset,miss]);
 await page.waitForFunction(()=>result);assert.equal(await page.locator('#msg').innerText(),expected);
 assert.equal(await page.evaluate(()=>JSON.stringify([active.p,active.contact,active.arrival])),before);
 await page.waitForFunction(()=>queue.length===3);
}assert.deepEqual(errors,[]);console.log('offline game, four outcomes, dropped frames, immutable flight and refill passed');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
