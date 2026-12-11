import fs from 'node:fs';
import {makeLibrary,rotate} from './runtime.mjs';
const read=f=>JSON.parse(fs.readFileSync(new URL(f,import.meta.url)));
const source=read('../suite-v6-legacy.json'), {joints}=read('../../stage1/neutral.json');
source.turnLeft=read('./left-turn.json');source.turnRight=read('./right-turn.json');
const lib=makeLibrary(source,joints);
const sub=(a,b)=>a.map((v,i)=>v-b[i]),dist=a=>Math.hypot(a[0],a[2]);
const angle=(a,b)=>Math.acos(Math.min(1,Math.abs(a.reduce((s,v,i)=>s+v*b[i],0))))*360/Math.PI;
function evalSeam(a,b){
 const old=Object.fromEntries(a.contacts), next=Object.fromEntries(b.contacts), dy=a.heading-b.heading;
 const targets=Object.keys(old).filter(n=>n in next).map(n=>sub(sub(old[n],a.root),rotate(sub(next[n],b.root),dy)));
 if(!targets.length)return null;
 const offset=targets.reduce((acc,v)=>acc.map((x,i)=>x+v[i]/targets.length),[0,0,0]);
 const drift=Math.max(...targets.map(v=>dist(sub(v,offset))));
 const root=dist(offset),local=Math.max(...a.b.slice(1).map((q,i)=>angle(q,b.b[i+1])));
 const speed=Math.abs(a.speed-b.speed);
 const joint=joints[1+a.b.slice(1).findIndex((q,i)=>Math.abs(angle(q,b.b[i+1])-local)<1e-8)][0];
 // Experimental seam limits (not anatomical limits). No hard-cut over the locomotion budget.
 const score=Math.max(root/.02,drift/.02,local/12,speed/.25);
 return {drift,root,local,joint,speed,score};
}
const edges=[
 ['stop',80,100,'start',0,25],['start',86,100,'walk',0,116],
 ['walk',0,116,'walk',0,116],['walk',0,116,'stop',0,16],
 ['start',15,78,'stop',17,75],['stop',80,100,'turnLeft',0,9],
 ['stop',80,100,'turnRight',0,9],
];
const audited=[];
for(const [from,lo,hi,to,start,end] of edges){
 let best=null,pass=0,count=0;
 for(let i=lo;i<=hi;i++)for(let j=start;j<=end;j++){
  if(to===from && (i<90||j>40))continue;
  const x=evalSeam(lib[from][i],lib[to][j]);
  if(!x)continue;
  count++;
  if(x.score<=1)pass++;
  if(!best||x.score<best.score)best={i,j,...x};
 }
 audited.push({from,to,candidates:count,pass,best});
}
console.log(JSON.stringify(audited,null,2));
