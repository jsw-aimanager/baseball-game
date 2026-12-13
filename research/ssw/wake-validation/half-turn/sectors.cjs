const fs=require('node:fs');
let s=fs.readFileSync(__dirname+'/../seam-incidence/model.cjs','utf8').split('const job=')[0];
s=s.replace('  pressure=add(pressure,scale(dir,load+', '  logs.push([dir[1]*(load+(strip(th,cp)-strip(theta,cp)))*.5*1.225*speed**2*R**2*2*pi/n,lock]);pressure=add(pressure,scale(dir,load+');
const {cycle,G,assert,row}=new Function('require','__dirname',s+'n=96;return {cycle,G,assert,row}')(require,__dirname);
row('seams','sector','az_deg','mean_N','cos1_N','sin1_N','A1_N','mean_lock','lock_A1');
for(const [name,pole] of [[2,G.two],[4,G.four]]){
 const frames=cycle(pole,720,'full');
 for(const f of frames)assert(Math.abs(f.logs.reduce((s,r)=>s+r[0],0)-f.y)<1e-9);
 function moments(x){
  const avg=x.reduce((a,b)=>a+b)/720;
  const [c,b]=[Math.cos,Math.sin].map(fn=>x.reduce((z,t,i)=>z+t*fn((i+.5)*Math.PI/360),0)/360);
  return [avg,c,b,Math.hypot(c,b)];
 }
 for(let j=0;j<96;j++){
  const f=moments(frames.map(r=>r.logs[j][0])),t=moments(frames.map(r=>r.logs[j][1]));
  row(name,j,j*3.75,...f,t[0],t[3]);
 }
}
