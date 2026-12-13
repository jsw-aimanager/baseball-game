'use strict';
const fs0=require('node:fs');
const src=fs0.readFileSync(__dirname+'/../seam-incidence/model.cjs','utf8').split("const job=")[0];
const poles=[['blue',[-.6669342652788022,.735285620470135,-.12063889143585894]],['shaft',[.9444368058301054,-.03932567483176288,-.3263320564891758]]];
const {P,G,X,Y,Z,pi,rad,scale,advance,align,initial,flow,row}=new Function('require','__dirname',src+
 'n=96;return {P,G,X,Y,Z,pi,rad,scale,advance,align,initial,flow,row}')(require,__dirname);
const looper=process.argv[3]==='looper';
const count=Number(process.argv[4]||360),rpm=looper?1200:1100,dt=60/rpm/count;
const a=-1.5*rad,v=looper?scale([0,Math.sin(a),-Math.cos(a)],90*.44704):scale(Z,150/3.6);
const w=scale(looper?Y:X,(looper?-1:1)*rpm*pi/30);
row('name','mode','phase_deg','Fx_N','Fy_N');
for(const [name,pole] of looper?poles:[['2',G.two],['4',G.four]]){
 for(const mode of looper?['full']:['base','full']){
  let s=initial(),b=initial();
  const q=align(pole,looper?Y:X),bottom=advance(q,Z,pi);
  for(let i=-count;i<count;i++){
   const at=q0=>advance(q0,w,(i+.5)*dt);
   const f=flow(v,at(q),w,looper?.889:.722,s,dt,mode);
   s=f.next;
   let force=f.force;
   if(looper){
    const g=flow(v,at(bottom),w,.889,b,dt,mode);b=g.next;
    force=g.force.map((x,j)=>x-f.force[j]);
   }
   if(i>=0)row(name,mode,(i+.5)*360/count,force[0],looper?force[1]:f.y);
  }
 }
}
