const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'캐치볼-0.2.html'),'utf8');
(async()=>{for(const flags of [['--enable-unsafe-swiftshader'],['--disable-webgl']]){
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox',...flags]});
 try{
 const p=await browser.newPage({offline:true,deviceScaleFactor:Number(process.env.TEST_DPR||1),viewport:{width:1280,height:800}}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 await p.addInitScript(()=>{});await p.setContent(html);
 await p.waitForFunction(()=>queue.length===3);
 await p.locator('button').click();
 const results=await p.evaluate(()=>{
 const base=active.p, at=active.arrival, pose={x:active.contact[0],y:active.contact[1],body:active.contact[0]};
 const check=(dx,dy,step=0)=>receive(active,at-.04,{x:pose.x+dx+step,y:pose.y+dy,body:pose.body+step});
 const zones=[check(0,0),check(.035,.138),check(.155,0),check(0,0,.36)].map(x=>x.zone);
 const weak=check(.035,.138),strong=check(0,0);
 const sizes=[];
 for(const [distance,offset] of [[17,0],[1,0],[.3,0],[1,.25]]){
   g.fillStyle='black';g.fillRect(0,0,w,h);hand={x:0,y:1.53};body=0;
   drawBall([offset,1.65,distance-eyeDepth],.13,base);
   if(backend==='WebGL'){const [sx,sy]=project(offset,1.65,distance-eyeDepth),size=sprite.clientWidth;g.drawImage(sprite,sx-size/2,sy-size/2,size,size)}
   const data=g.getImageData(0,0,canvas.width,canvas.height).data;let lo=canvas.width,hi=-1;
   for(let i=0;i<data.length;i+=4)if(data[i]+data[i+1]+data[i+2]>120){const x=(i/4)%canvas.width;lo=Math.min(lo,x);hi=Math.max(hi,x)}
   sizes.push({distance,offset,width:(hi-lo+1)/(canvas.width/w),backend})
 }
 const speeds=[55,77].map(speed=>{const f=prepare({...base,speed});return f.arrival});
 const rotated=BallPhysics.orientation(base,.012).some((n,i)=>Math.abs(n-BallPhysics.initial(base)[i])>.01);
 const nominal={...base,pitch:8.8,yaw:.94,speed:77};const r=returnConditions(nominal,0,{x:0,y:1.53},strong.grip,false);
 const wild=returnConditions(base,0,{x:.95,y:2.2},weak.grip,true);
 return {zones,sizes,speeds,rotated,returns:[aiReceives(prepare(r)),aiReceives(prepare(wild))],transfer:[strong.transfer,weak.transfer]}
 });
 console.log(JSON.stringify(results));assert.deepEqual(results.zones,['pocket','wrist','edge','miss']);
 for(const [i,expected] of [4.16,70.74,237.7,72.95].entries())assert(Math.abs(results.sizes[i].width-expected)<4);
 assert(results.speeds[0]>results.speeds[1]);assert(results.rotated);assert(results.transfer[1]>results.transfer[0]);assert.deepEqual(results.returns,[true,false]);
 // Run event handlers across the real state machine; inject contact time so both schedules are repeatable.
 for(const rushedCase of [false,true]){
 await p.evaluate(rush=>{
 const now=performance.now();next(now);released=true;releaseAt=now-1000*active.arrival+20;
 const pointer=(type,x,y,t)=>{const e=new PointerEvent(type,{clientX:x,clientY:y,button:0});Object.defineProperty(e,'timeStamp',{value:t});canvas.dispatchEvent(e)};
 const hx=active.contact[0],hy=active.contact[1];
 const x=w/2+focal*(1/eyeDepth-.22)*hx,y=h*.47+focal*((1.65-hy)/eyeDepth+.22*(hy-1.53));
 pointer('pointerdown',x,y,now);resolveContact(now+21);
 if(stage!=='transfer'||rushed)throw Error(stage);
 if(!rush){handReady=now-1;frame(now);if(stage!=='held')throw Error(stage)}
 pointer('pointerdown',w/2,h/2,now+30);
 if(rushed!==rush)throw Error('rush');
 if(rush){handReady=now-1;frame(now)}
 },rushedCase);
 await p.waitForFunction(()=>stage==='throw');await p.evaluate(()=>{releaseAt=performance.now()-(outgoing.end+.02)*1000;frame(performance.now());if(stage!=='finish')throw Error(stage)});
 }
 assert.deepEqual(errors,[]);
 }finally{await browser.close()}
}})().catch(e=>{console.error(e);process.exitCode=1});
