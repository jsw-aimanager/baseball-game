// Optional UI suite: requires Playwright and a Chromium installation. Does not install packages.
const {chromium}=require('playwright'),fs=require('fs'),assert=require('node:assert/strict'),path=require('node:path');
const htmlPath=path.join(__dirname,'실험실-v5.html');
(async()=>{
const browser=await chromium.launch({...(process.env.CHROMIUM_PATH?{executablePath:process.env.CHROMIUM_PATH}:{}),headless:true,args:['--no-sandbox']});
const context=await browser.newContext({offline:true,viewport:{width:1440,height:1000}}),page=await context.newPage(),errors=[];
page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
try{
 await page.setContent(fs.readFileSync(htmlPath,'utf8'));await page.waitForFunction(()=>Lab?.baseline);
 const original=await page.evaluate(()=>Lab.baseline.end);
 await page.locator('#mode').selectOption('human');await page.waitForFunction(()=>Lab.human.ready.length===3,{timeout:30000});
 const initial=await page.evaluate(()=>Lab.human);assert(initial.ready.every(x=>!x.error));// Preparation budget is reported, not a universal hardware guarantee.
 await page.locator('#rpmSpread').fill('0');await page.waitForFunction(()=>Lab.human.ready.length>=1&&Lab.human.ready[0].p.rpm===2400,{timeout:30000});const rpmDisabled=await page.evaluate(()=>Lab.human.ready[0]);assert.equal(rpmDisabled.p.speed,initial.ready[0].p.speed);assert.deepEqual(rpmDisabled.standardized,initial.ready[0].standardized);await page.locator('#rpmSpread').fill('165');await page.waitForFunction(()=>Lab.human.ready.length===3&&Lab.human.ready[0].rpmSpread===165,{timeout:30000});
 await page.locator('#rate').selectOption('0.01');await page.locator('#humanThrow').click();
 const live=await page.evaluate(()=>({last:Lab.human.last,end:Lab.flight.end,first:Lab.flight.samples[0]}));assert.equal(live.last.sequence,1);assert(live.last.actualSpeed>=133&&live.last.actualSpeed<=147);assert(Math.hypot(live.last.actualHome[0]-live.last.target.x,live.last.actualHome[1]-live.last.target.y)<.001);
 await page.waitForFunction(()=>Lab.human.ready.length===3,{timeout:30000});const refill=await page.evaluate(()=>Lab.human);assert.equal(refill.ready[2].sequence,4);
 const expected=await page.evaluate(()=>HumanPitch.plan(inputs(),document.getElementById('seed').value,5,2,accuracyInputs()));
 await page.locator('#aimEdit').check();
 async function point(x,y){return await page.evaluate(([x,y])=>{const r=scene.getBoundingClientRect(),p=project([x,y,0],r.width,r.height);return {x:r.left+p[0],y:r.top+p[1]};},[x,y]);}
 const a=await point(.12,1.45);await page.mouse.click(a.x,a.y);
 await page.locator('#humanThrow').click();assert.equal(await page.evaluate(()=>Lab.human.last.sequence),1);assert((await page.locator('#humanNotice').innerText()).includes('준비'));
 const b=await point(-.15,1.6);await page.mouse.move(a.x,a.y);await page.mouse.down();await page.mouse.move(b.x,b.y,{steps:8});await page.mouse.up();
 const aimChanged=await page.evaluate(()=>({human:Lab.human,end:Lab.flight.end}));assert.deepEqual(aimChanged.end,live.end);assert(Math.abs(aimChanged.human.aim.x+.15)<.0002);assert(Math.abs(aimChanged.human.aim.y-1.6)<.0002);
 await page.waitForFunction(()=>Lab.human.ready.length===3,{timeout:30000});const aimed=await page.evaluate(()=>Lab.human);
 assert.equal(aimed.ready[0].sequence,2);assert.deepEqual(aimed.ready[0].standardized,expected.standardized);assert.equal(aimed.ready[0].p.speed,expected.p.speed);assert.equal(aimed.ready[0].p.rpm,expected.p.rpm);assert.deepEqual(aimed.ready[0].offset,expected.offset);
 await page.locator('#scene').focus();await page.keyboard.press('ArrowUp');assert(Math.abs(await page.locator('#ty').inputValue()-1.62)<.0002);
 // Nonzero yaw/pitch: mouse world-plane inverse must still agree with project().
 await page.locator('#aimEdit').uncheck();const rect=await page.locator('#scene').boundingBox();await page.mouse.move(rect.x+rect.width/2,rect.y+rect.height/2);await page.mouse.down();await page.mouse.move(rect.x+rect.width/2+25,rect.y+rect.height/2-15);await page.mouse.up();await page.locator('#aimEdit').check();const c=await point(.08,1.5);await page.mouse.click(c.x,c.y);assert(Math.abs(Number(await page.locator('#tx').inputValue())-.08)<.0002);assert(Math.abs(Number(await page.locator('#ty').inputValue())-1.5)<.0002);
 await page.locator('#pause').click();const frozen=await page.evaluate(()=>Lab.elapsed);await page.waitForTimeout(100);assert.equal(await page.evaluate(()=>Lab.elapsed),frozen);assert.deepEqual(await page.evaluate(()=>Lab.flight.end),live.end);
 await page.locator('#spread').fill('6');await page.waitForTimeout(400);assert.equal(await page.evaluate(()=>Lab.human.active),false);assert((await page.locator('#humanNotice').innerText()).includes('0~5'));
 // 0% and gain100: same planned speed/RPM and exact aim, no perturbation.
 await page.locator('#spread').fill('0');await page.locator('#rpmSpread').fill('0');await page.locator('#accuracyGain').fill('100');await page.locator('#speed').fill('100');await page.locator('#rpm').fill('1000');await page.locator('#tx').fill('0.1');await page.locator('#ty').fill('1.4');await page.locator('#humanReset').click();
 await page.waitForFunction(()=>Lab.human.ready.length===3&&Lab.human.ready[0].p.speed===100,{timeout:30000});const zero=await page.evaluate(()=>Lab.human);assert(zero.ready.every(x=>x.p.speed===100&&x.p.rpm===1000&&x.offset.x===0&&x.offset.y===0));
 await page.locator('#humanThrow').click();const zeroLive=await page.evaluate(()=>({end:Lab.flight.end,last:Lab.human.last,home:homeShot.end}));assert(Math.hypot(zeroLive.home.p[0]-.1,zeroLive.home.p[1]-1.4)<.001);
 await page.locator('#replay').click();assert.deepEqual(await page.evaluate(()=>Lab.flight.end),zeroLive.end);assert.equal(await page.evaluate(()=>Lab.human.last.sequence),1);
 await page.waitForFunction(()=>Lab.human.ready.length===3,{timeout:30000});await page.locator('#humanReset').click();await page.waitForFunction(()=>Lab.human.ready.length===3,{timeout:30000});
 await page.evaluate(()=>{document.getElementById('humanThrow').click();document.getElementById('humanThrow').click();document.getElementById('humanThrow').click();document.getElementById('humanThrow').click();});
 assert.equal(await page.evaluate(()=>Lab.human.last.sequence),3);assert.equal(await page.evaluate(()=>Lab.human.nextSequence),4);assert.equal(await page.evaluate(()=>Lab.human.ready.length),0);
 await page.waitForFunction(()=>Lab.human.ready.length===3,{timeout:30000});assert.deepEqual(await page.evaluate(()=>Lab.human.ready.map(x=>x.sequence)),[4,5,6]);
 await page.locator('summary').filter({hasText:'120FPS'}).click();await page.locator('#diagnose').click();await page.waitForFunction(()=>Lab.diagnosis()!==null,{timeout:15000});const diagnosis=await page.evaluate(()=>Lab.diagnosis());

 await page.locator('#mode').selectOption('experiment');await page.waitForFunction(()=>Lab.baseline?.p.speed===100,{timeout:30000});assert.equal(await page.evaluate(()=>Lab.human.active),false);await page.locator('#variable').selectOption('rpm');await page.locator('#compareValue').fill('2000');await page.locator('#compare').click();await page.waitForFunction(()=>Lab.comparison?.p.rpm===2000);assert.deepEqual(await page.evaluate(()=>Lab.comparison.samples[0].v),await page.evaluate(()=>Lab.baseline.samples[0].v));
 assert.deepEqual(errors,[]);console.log(JSON.stringify({offline:true,fileScheme:'exact single HTML bytes loaded offline via setContent; file:// is a separate system-policy test',initial:{firstMs:initial.firstReadyMs,threeMs:initial.initialReadyMs},refillMs:refill.lastReadyMs,afterAim:{firstMs:aimed.firstReadyMs,threeMs:aimed.initialReadyMs,aim:aimed.aim},firstActual:live.last,latestAimAndSeedInvariant:true,cameraInverse:true,keyboard:true,emptyQueue:true,replay:true,pause:true,zeroVariation:true,ABRegression:true,diagnosis,errors},null,2));
}finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
