// Run from game/v082 after browser.py. Use the actual JS embedded in each product.
const fs=require('node:fs'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8'),load=f=>JSON.parse(read('tmp/'+f+'.json'));
function kernel(path){
 const s=read(path),w={},src=s.split('<script id="physics">')[1].split('</script>')[0];
 const data=s.split('<script>window.OLB3SeamData=')[1].split('</script>')[0];
 new Function('window','window.OLB3SeamData='+data+'\n'+src)(w);
 return {src,P:w.BallPhysics};
}
const old=kernel('../v08/catchball-0.8.1.html'),game=kernel('catchball-0.8.2.html'),lab=kernel('../../lab/Baseball-Aero-Lab-2.2.html');
assert.equal(game.src,lab.src);
const rows=load('lab'),{four,two}=rows;
for(const k of ['p','v'])assert.deepEqual(four.input.state[k],two.input.state[k]);
assert.deepEqual(four.input.air,two.input.air);assert.notDeepEqual(four.input.state.q,two.input.state.q);
const delta=(x,y)=>Math.hypot(...x.map((v,i)=>v-y[i]));
const modes=['legacy','separation','recovery','first-hit'];
const report={shared:true,baseline:[],grips:[],replay:[]};
function run(kernel,state,air,h=.002,duration=.6,client=false){
 let a=state,w=air.angularVelocity;
 for(let i=0;i<Math.round(duration/h);i++){
  if(client)a={t:a.t,p:a.p,v:a.v,q:a.q,distance:0};
  a=(kernel.P.flightStep??kernel.P.step)(a,h,client?{...air,angularVelocity:w}:air);
  w=a.w??w;assert.ok([...a.p,...a.v,...w,...a.q].every(Number.isFinite));
  assert.ok(Math.abs(Math.hypot(...a.q)-1)<1e-10);
 }
 return {p:a.p,v:a.v,q:a.q,w};
}
const launch=x=>({t:0,p:x.p,v:x.v,q:x.q,distance:0});
for(const x of load('verify_pointer_play').flatMap(r=>r.trace.filter(t=>t.type==='release'))){
 const state=launch(x),air={...x.params,angularVelocity:x.w};
 assert.equal(air.aeroModel,'A');assert.equal(air.spinDecay,false);
 for(const aeroModel of ['A','B']){
  const a={...air,aeroModel},b={...a};delete b.sswMode;delete b.spinDecay;
  const before=run(old,state,b,.002,.25),after=run(game,state,a,.002,.25,true);
  assert.deepEqual(before,after);
  if(aeroModel==='B')for(const sswMode of modes)assert.deepEqual(run(lab,state,{...a,sswMode,seamOn:false},.002,.25),before);
  report.baseline.push([x.side,aeroModel,delta(before.p,after.p)]);
 }
}
for(const mode of modes.slice(1)){
 const round=load(mode);assert.ok(round.returns&&round.release.some(x=>x.side==='player'));
 for(const x of round.release.slice(0,2)){
  const s=launch(x),a={...x.params,angularVelocity:x.w};
  assert.ok(a.spinDecay&&a.sswMode===mode);
  const g=run(game,s,a,.002,.25,true),l=run(lab,s,a,.002,.25);
  const diff=Object.fromEntries(Object.keys(g).map(k=>[k,delta(g[k],l[k])]));
  assert.ok(Math.max(...Object.values(diff))<1e-8);
  report.replay.push({mode,side:x.side,diff,mmVsLegacy:1000*delta(g.p,run(game,s,{...a,sswMode:'legacy'},.002,.25).p)});
 }
}
for(const grip of ['four','two']){
 const {state,air}=rows[grip].input;
 for(const sswMode of modes){
  const a={...air,sswMode},off=run(game,state,{...a,seamOn:false});
  assert.deepEqual(off,run(old,state,{...a,seamOn:false}));
  const [coarse,mid,fine]=[.002,.001,.0005].map(h=>run(game,state,a,h));
  assert.deepEqual(coarse,run(lab,state,a));
  report.grips.push({grip,sswMode,mmVsOff:fine.p.map((v,i)=>(v-off.p[i])*1000),mm2to1:delta(coarse.p,mid.p)*1000,mm1to05:delta(mid.p,fine.p)*1000});
 }
}
console.log(JSON.stringify(report,null,1));
