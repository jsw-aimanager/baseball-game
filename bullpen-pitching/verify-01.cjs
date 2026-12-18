// Node 18+. Tests the actual inlined simulation, no packages or network.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'Bullpen-0.1.html'),'utf8');
const js=html.slice(html.indexOf('<script>')+8,html.indexOf('const canvas=document.'));
const {Pen,Aero,frame,world,sweep,joint,pitcher,len,sub,hand,plan,RELEASE,H,rot,add,mul}=vm.runInNewContext(js+';({Pen,Aero,frame,world,sweep,joint,pitcher,len,sub,hand,plan,RELEASE,H,rot,add,mul})');
let count=0;
function ok(cond,label){assert(cond,label);count++;console.log('PASS',label)}
function ticks(g,n){for(let i=0;i<n;i++)g.step()}
function start(id){
 const sounds=[],g=new Pen((k,v)=>sounds.push([k,v]),id-1);
 g.sounds=sounds;g.target=[0,.91];ticks(g,70);g.input('confirm');ticks(g,450);return g
}
function aim(g,x,y){g.input('move',(x-g.m.center[0])/.00114,(g.m.center[1]-y)/.00114)}
const a=start(1),b=start(1);
ok(a.m.center[1]<.66&&a.hint[1]>.90,'confirm and lower');
aim(a,0,.91);aim(b,.4,1.3);ticks(a,320);ticks(b,320);
ok(a.mode==='flight'&&len(sub(a.ball.p,hand(RELEASE,a.launch)))<1e-8,'hand release');
const tangent=mul(sub(hand(RELEASE,a.launch),hand(RELEASE-1e-6,a.launch)),1e6);
ok(len(sub(tangent,a.ball.v))<.01,'throw tangent');
const initial=len(a.ball.w);
for(let i=0;i<240;i++){
 if(i===142)b.input('shift',1);
 a.step();b.step();assert.deepEqual(a.ball.p,b.ball.p);assert.deepEqual(a.ball.v,b.ball.v)
}
ok(a.mode==='flight'&&initial>len(a.ball.w),'240 identical flight ticks, real spin decay');
ticks(a,80);ticks(b,80);
ok(a.ball.phase==='caught'&&a.score===1&&a.sounds.filter(v=>v[0]==='pocket').length===1,'manual catch without Shift, one impact');
ok(b.score===0&&!b.sounds.some(v=>v[0]==='pocket'),'off-target with Shift');
const old=a.ball;ticks(a,820);
ok(a.serial===2&&old!==a.ball&&len(sub(old.p,a.ball.p))>1,'new ball and old trajectory');
const miss=start(7);aim(miss,0,.91);ticks(miss,650);
ok(miss.score===0&&miss.ball.result==='미트 밖으로 놓침','AI seed 7 misses despite same presentation');
miss.input('shift',1);ticks(miss,550);
ok(miss.score===0&&miss.events.some(e=>e.kind==='net')&&miss.events.some(e=>e.kind==='ground'),'late Shift cannot rewind, net and ground');
const rim=start(6);aim(rim,0,.91);ticks(rim,650);
ok(rim.score===0&&rim.sounds.some(v=>v[0]==='edge'),'glancing leather rebound');
const m=frame([0,.91,.565]);
for(const x of [0,.12,.31]){
 const A=world(m,[x,0,-.23]),B=world(m,[x,0,.23]),hit=sweep(A,B,m,m);
 ok(x===0?hit.secure:x===.12?hit.part==='rim'&&!hit.secure:!hit,'460 mm swept '+x);
 if(!x)ok(!sweep(B,A,m,m)?.secure,'rear rejected')
}
const point=[0,.91,.565];
ok(sweep(point,point,frame([-.21,.91,.565]),frame([.21,.91,.565])),'moving mitt only');
const g=start(3);g.input('move',60,0);const x=g.target[0];g.input('move',-4,0);
ok(Math.abs(g.target[0]-x+4*.00114)<1e-8,'small reversal');
aim(g,-.14,.89);ticks(g,100);const z=g.m.center[2];g.input('shift',1);g.input('shift',1);g.input('shift',2);ticks(g,49);
ok(g.extensions===1&&z-g.m.center[2]>.1,'one forward extension');ticks(g,110);
ok(Math.abs(z-g.m.center[2])<.001,'extension recovers');
const f=g.feet[0].foot;g.input('step',1);ticks(g,94);
ok(g.x>0&&len(sub(f,g.feet[0].foot))<1e-8,'support foot');
ticks(g,140);g.input('step',-1);ticks(g,215);
ok(Math.abs(g.x)<.0001,'return step');
let maxError=0;
for(let i=0;i<1300;i++){
 const p=pitcher(i*.002,g.launch);
 for(const l of p.limbs)for(const [a,b,L] of [['hip','knee',.529],['knee','ankle',.529],['shoulder','elbow',.355],['elbow','palm',.399]]){
  maxError=Math.max(maxError,Math.abs(len(sub(l[a],l[b]))-L))
 }
}
ok(maxError<1e-6,'pitcher bone lengths');
for(const x of [-.49,.43])for(const y of [.45,1.36]){
 g.lower=false;g.target=[x,y];ticks(g,180);
 assert(Math.abs(len(sub(g.wrist,g.elbow))-.375)<1e-6);assert(Math.abs(len(sub(g.shoulder,g.elbow))-.32)<1e-6)
}
ok(true,'catcher arm stays fixed at limits');
if(process.argv[2]){
 const ref=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));let worst=0,spin=0;
 for(const row of ref.cases){
  let s=row.start;
  for(let i=0;i<row.n;i++){const w=s.w;s=Aero.spinStep(s,.002,{...row.p,angularVelocity:w,ground:false});s.w??=w}
  worst=Math.max(worst,len(sub(s.p,row.end.p)));spin=Math.max(spin,len(sub(s.w,row.end.w)))
 }
 ok(worst<.0005&&spin<.01,'reference '+ref.cases.length+' position m '+worst+' angular rad/s '+spin)
}
console.log(count,'assertion groups passed')
