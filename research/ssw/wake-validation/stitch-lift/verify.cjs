'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=file=>fs.readFileSync(file,'utf8').trim().split('\n').slice(1).map(l=>l.split(',').map(x=>isNaN(+x)?x:+x));
const lift=data('lift.csv'),turns=data('../phase-lift/turns.csv').filter(r=>r[0]===240&&r[1]===1100&&r[2]===25);
const avg=(a,j)=>a.reduce((s,r)=>s+r[j],0)/a.length;
const out=(...a)=>console.log(a.map(x=>typeof x==='number'?+x.toFixed(7):x).join(','));
assert.equal(turns.length,3);
out('test','unit','source2','source4','sourceDelta','model2','model4','modelDelta','oddDelta');
for(const [rpm,j,a,b] of [[1100,4,avg(turns,4),avg(turns,5)],[1500,9,.17,.18]]){
 const get=(tag,n)=>lift.find(r=>r[0]===tag&&Math.abs(r[2])===rpm&&r[3]===n)[j];
 const diff=t=>get(t,4)-get(t,2);
 out(rpm,j===4?'N':'CL',a,b,b-a,get('w7',2),get('w7',4),diff('w7'),(diff('w7')-diff('rev'))/2);
 assert(Math.abs(diff('dense')-diff('w7'))<.00002);
}
const coords=data('xyz.csv'),remove=data('remove.csv');
assert.equal(coords.length,1944);
for(let i=1;i<=108;i++){
 for(const side of [-1,1]){
  const pts=coords.filter(r=>r[0]===i&&r[1]===side);
  assert.equal(pts.length,9);
  for(const p of pts)assert(Math.abs(Math.hypot(...p.slice(3))-37.322)<1e-7);
 }
 for(const n of [2,4]){
  const deltas=remove.filter(r=>r[0]===n&&r[1]===i);
  assert.equal(deltas.length,2);
  assert(Math.abs(deltas[0][3]-deltas[1][3])<1e-6);
 }
}
const flights=data('looper.csv');
out('holdout','height','pole','dt_ms','targetX','targetY','modelX','modelY','pass');
for(const [h,x,y] of [[.6604,85.6675,199.5744],[.889,122.6771,237.7945]])
 for(const pole of ['blue','shaft'])for(const [tag,dt] of [['original',2],['w7',2],['w7',1]]){
  const r=flights.filter(l=>l[0]===tag&&l[1]===h&&l[2]===pole&&l[3]===dt);
  assert.equal(r.length,4);
  const dx=avg(r,5),dy=avg(r,6);
  out(tag,h,pole,dt,x,y,dx,dy,Math.abs(dx/x-1)<=.25&&Math.abs(dy/y-1)<=.25);
 }
