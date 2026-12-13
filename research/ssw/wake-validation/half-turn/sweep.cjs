const fs=require('node:fs');
const geo=fs.readFileSync(__dirname+'/../stitch-lift/model.cjs','utf8').split("function lift(")[0];
const layer=fs.readFileSync(__dirname+'/../seam-incidence/model.cjs','utf8').split('const job=')[0];
function build(reverse,hmod,n){
 let src=layer.replace(/const source=.*;/,'const source=geometry;')
  .replaceAll('P,G,standard,stitch,align','P,G,standard,stitch,arc,align')
  .replace('let n=24;', 'let n='+n+';')
  .replace('script.replace(hook', "script.replace('hM/nu','hM*(n.factor||1)/nu').replace(hook")
  .replace('const arms=','standard.forEach(m=>m.factor=1+hmod*dot(m,G.four));const arms=');
 const shape=reverse?geo.replace('i+.5*u','i-.5*u'):geo;
 return new Function('require','__dirname','geometry','hmod',src+'return {G,arc,unit,cross,dot,scale,add,rad,pi,row,assert,X,Y,Z,advance,align,initial,flow,standard}')(require,__dirname,shape,hmod);
}
const {G,arc,unit,cross,dot,scale,add,rad,pi,row,assert,X,Y,Z,advance,align,initial}=build(false,0,96);
const A=G.two,B=G.four,C=unit(cross(A,B));
const offset=(a,b)=>unit(add(A,add(scale(C,Math.tan(a*rad)),scale(B,Math.tan(b*rad)))));
function gaps(axis){
 const u=unit(cross(axis,Math.abs(dot(axis,B))<.99?B:A)),v=cross(axis,u),a=[];
 let p=dot(axis,arc(0));
 for(let i=1;i<=2160;i++){
  const t=i/2160,q=dot(axis,arc(t));
  if(p*q<0){
   const m=arc(t-q/(q-p)/2160);
   a.push(Math.atan2(dot(m,v),dot(m,u))/rad);
  }
  p=q;
 }
 a.sort((x,y)=>x-y);
 return a.map((x,i)=>a[i+1]===undefined?360+a[0]-x:a[i+1]-x).sort((x,y)=>x-y);
}

function stat(x){
 const N=x.length,mean=a=>a.reduce((s,t)=>s+t,0)/N;
 const amp=k=>2*Math.hypot(...[Math.sin,Math.cos].map(fn=>mean(x.map((v,i)=>v*fn((i+.5)*2*pi*k/N)))));
 const odd=mean(x.map((v,i)=>((v-x[(i+N/2)%N])/2)**2));
 return [mean(x),Math.min(...x),100*mean(x.map(v=>+(v<0))),amp(1),amp(2),amp(4),Math.sqrt(odd)];
}
const cases=[['ref',A],['4S',B],['Vreverse',A,true],['hPlus',A,false,.1],['hMinus',A,false,-.1],
 ['noBL',A,false,0,'instantBL'],['noLock',A,false,0,'noLock'],['reset180',A],
 ...[-35,-10,-5,5,10,35].map(a=>['az'+a,offset(a,0)]),...[-10,-5,5,10].map(a=>['tilt'+a,offset(0,a)])];
const count=Number(process.argv[3]||360);
row('case','steps','crossings','min_gap_deg','mean_N','min_N','negative_pct','A1_N','A2_N','A4_N','odd_rms_N');
for(const [name,pole,rev=false,h=0,mode='full'] of cases){
 const {flow,initial:init}=build(rev,h,96);
 const w=scale(X,1100*pi/30),dt=60/1100/count,q=align(pole,X),v=scale(Z,150/3.6);
 let s=init(),y=[];
 for(let i=-count;i<count;i++){
  if(name==='reset180'&&i%(count/2)===0)s=init();
  if(mode==='noLock')s.forEach(a=>a[2]=-1);
  const f=flow(v,advance(q,w,(i+.5)*dt),w,.722,s,dt,mode);
  s=f.next;if(i>=0)y.push(f.y);
 }
 const gap=gaps(pole);
 assert(gap.length===(name==='4S'?4:2));
 row(name,count,gap.length,gap[0],...stat(y));
}
