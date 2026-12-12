import {supportSolver} from './support.mjs';
import {initial,decide,wrap} from '../../stage3/decision.mjs';
const D=Math.PI/180;
export const rotate = ([x,y,z],a)=>[Math.cos(a)*x-Math.sin(a)*z,y,Math.sin(a)*x+Math.cos(a)*z];
const add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i]);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[2]-b[2]);
function qHead([x,y,z,w]) {return Math.atan2(-2*(x*z+w*y),1-2*(x*x+y*y));}
const wt=(a,b)=>2*Math.acos(Math.max(-1,Math.min(1,Math.abs(a.reduce((v,x,i)=>v+x*b[i],0)))));
function pose(c,i){
 const root=c.target_root[i], b=c.b.map(q=>q[i]), contacts=[];
 for (const side of ['Left','Right']) for(const [j,part] of ['heel','toe'].entries())
  if(c.contacts.some(([s,p,lo,hi])=>s===side&&p===part&&c.start+i>=lo&&c.start+i<=hi))
   contacts.push([side+part,c.markers[side].post[j][i]]);
 const speed=dist(c.target_root[Math.max(0,i-1)],c.target_root[Math.min(c.target_root.length-1,i+1)])/
     ((i===0||i===c.target_root.length-1)?c.dt:2*c.dt);
 return {root,b,contacts,speed,heading:qHead(b[0])};
}
export function makeLibrary(data,joints){
 const ready={joints};
 for(const [name,c] of Object.entries(data))
  ready[name]=c.target_root.map((_,i)=>pose(c,i));
 return ready;
}
export function runner(lib, continuous=false){
 const solve=supportSolver(lib.joints);
 const world=(p,o,y)=>add(rotate(p,y),o);
 let consumedLook=null, pending=0, name='stop', i=lib.stop.length-1, yaw=-lib.stop[i].heading,
   origin=rotate([-lib.stop[i].root[0],0,-lib.stop[i].root[2]],yaw),
   tick=0, phase='idle', perception=initial(), accepted=0, transitions=[], windows=new Map();
 const cur=()=>lib[name][i];
 const pelvis=()=>world(cur().root,origin,yaw);
 function change(to,index,why){
   const a=cur(), b=lib[to][index], y=wrap(yaw+a.heading-b.heading);
   const root=pelvis(), common=a.contacts.filter(([n])=>b.contacts.some(([m])=>m===n));
   const delta=common.length? common.map(([n,v])=>sub(world(v,origin,yaw),rotate(b.contacts.find(([m])=>m===n)[1],y))):
        [sub(root,rotate(b.root,y))];
   const pos=delta.reduce((res,d)=>add(res,d),[0,0,0]).map(v=>v/delta.length);pos[1]=0;
   const newRoot=world(b.root,pos,y);
   transitions.push({tick,from:name+':'+i,to:to+':'+index,why,shared:common.length,
      rootJump:dist(root,newRoot),speedJump:Math.abs(a.speed-b.speed),
      maxAngle:Math.max(...a.b.slice(1).map((q,j)=>wt(q,b.b[j+1])))/D});
   origin=pos;yaw=y;name=to;i=index;
 }
 function seamDistance(a,b){
   const y=a.heading-b.heading;
   const filtered=a.contacts.filter(([n])=>b.contacts.some(([m])=>m===n));
   if(!filtered.length)return .2;
   const ds=filtered.map(([n,v])=>dist(sub(v,a.root),rotate(sub(b.contacts.find(([m])=>m===n)[1],b.root),y)));
   return Math.max(...ds);
 }
 function best(to,lo,hi){
   const a=cur();let best=lo,cost=Infinity;
   for(let j=lo;j<=hi;j++){
     const b=lib[to][j], common=a.contacts.filter(([n])=>b.contacts.some(([m])=>m===n)).length;
     const angular=a.b.slice(1).reduce((v,q,k)=>v+wt(q,b.b[k+1])**2,0);
     const next=angular+3*Math.abs(a.speed-b.speed)+(common===0?4:0)+35*seamDistance(a,b);
     if(next<cost){best=j;cost=next;}
   }return best;
 }
 function step(input){
   tick++;
   const before=pelvis(), contact=cur().contacts.map(([n])=>n), canReplant=phase==='idle' || phase==='walk'&&contact.length>=2;
   const d=decide(perception,{actor:{eye:[0,1.6,0],yaw:wrap(yaw+cur().heading),canReplant,air:contact.length===0,ownBall:false},controls:{yaw:input.look,move:input.forward}});
   perception=d.state;
   pending=!input.forward&&phase==='walk'?pending+1:0;
   if(phase==='idle'){
      if(d.intent.stepTurnYaw!==null&&(consumedLook===null||Math.abs(wrap(input.look-consumedLook))>40*D)){
        const to=wrap(input.look-(yaw+cur().heading))<0?'turnLeft':'turnRight';
        phase='turn';consumedLook=input.look;accepted++;change(to,0,'step-turn');
      } else if(input.forward){phase='start';change('start',continuous?0:best('start',0,20),'W down');}
   } else if(phase==='walk'&&!input.forward&&canReplant&&(seamDistance(cur(),lib.stop[best('stop',0,continuous?70:16)])<.075 || pending>=30)){phase='stop';change('stop',best('stop',0,continuous?70:16),'W up');}
   else if(phase==='start'&&!input.forward&&contact.length>=3&&i>=12){phase='stop';change('stop',best('stop',continuous?100:24,continuous?169:55),'W up during start');}
   else if(i<lib[name].length-1){i++;}
   else if(phase==='start'){phase='walk';change('walk',continuous?0:best('walk',0,78),'start end');}
   else if(phase==='walk'){change('walk',best('walk',0,78),'cycle');}
   else {phase='idle';}
   const after=pelvis(), p=cur(), current=new Set();
   for(const [id,pt] of p.contacts){
      const actual=world(pt,origin,yaw);current.add(id);
      if(!windows.has(id)) windows.set(id,actual);
   }
   for(const id of windows.keys()) if(!current.has(id))windows.delete(id);
   const drift=Math.max(0,...p.contacts.map(([id,pt])=>dist(world(pt,origin,yaw),windows.get(id))));
   const solved=solve(after,p.b,yaw,p.contacts.map(([id,pt])=>[id,world(pt,origin,yaw)]),transitions.at(-1)?.tick===tick);
   return {tick,name,i,phase,contacts:p.contacts.length,rawDrift:drift,...solved,yaw,heading:wrap(yaw+p.heading),
     rawMoved:dist(after,before),turnPending:d.intent.turnPending,accepted,transition:transitions.at(-1)?.tick===tick?transitions.at(-1):null};
 }
 return {step};
}
