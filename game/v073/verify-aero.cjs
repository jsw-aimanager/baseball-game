const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');

function kernel(version){
  const html=fs.readFileSync(path.join(__dirname,'..','캐치볼-'+version+'.html'),'utf8');
  const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)].map(match=>match[1]);
  const index=scripts.findIndex(script=>script.includes('root.BallPhysics.workerSource='));
  const context={};context.window=context;vm.createContext(context);
  for(const script of scripts.slice(index-1,index+1))vm.runInContext(script,context);
  return context.BallPhysics;
}
const old=kernel('0.7.2.1'),next=kernel('0.7.3');
const worker={};worker.self=worker;vm.createContext(worker);
vm.runInContext(next.workerSource,worker);
const seed={speed:126,rpm:2292,axis:0,gyro:0,phase:90,preset:'four',drag:.35,seam:.02,seamOn:true,ground:false};
const v=[0,0,-35],q=next.initial(seed);
const pressure=.5*1.225*Math.PI*next.R**2*35**2;
const omega=2292*2*Math.PI/60,S=next.R*omega/35;
const close=(actual,expected,tol=1e-10)=>assert(Math.abs(actual-expected)<tol,{actual,expected});
close(next.forces(v,q,seed).magnus[1]/pressure,.09+.6*S);
close(next.forces(v,q,{...seed,rpm:60}).magnus[1]/pressure,1.5*next.R*2*Math.PI/35);
close(next.forces(v,q,{...seed,rpm:0}).magnus[1],0);
close(next.forces(v,q,{...seed,angularVelocity:[0,0,omega]}).magnus[1],0);
close(next.forces(v,q,{...seed,angularVelocity:[omega,0,2*omega]}).magnus[1]/pressure,.09+.6*S);
const top=next.forces(v,q,{...seed,angularVelocity:[-omega,0,0]}).magnus;
assert(top[1]<0);
assert(next.forces(v,q,{...seed,angularVelocity:[0,omega,0]}).magnus[0]<0);
assert(next.forces(v,q,{...seed,rpm:5500}).magnus.every(Number.isFinite));
assert(next.forces([1,0,-35],q,{...seed,wind:[1,0,0]}).total.every((n,i)=>n===next.forces(v,q,seed).total[i]));
assert.deepEqual(Array.from(next.forces(v,q,seed).seam),Array.from(old.forces(v,q,seed).seam));
assert.equal(next.length(next.forces(v,q,{...seed,aeroModel:'B'}).seam),0);
assert.deepEqual(Array.from(next.forces(v,q,seed).magnus),Array.from(next.forces(v,q,{...seed,aeroModel:'B'}).magnus));
function fly(P,params){
  let state={t:0,p:[0,1.7,8],v:[...v],q:[...q],distance:0};
  while(state.p[2]>0&&state.t<1){
    const next=P.step(state,.002,params);
    if(next.p[2]<=0){
      let lo=0,hi=.002;
      for(let i=0;i<24;i++){
        const mid=(lo+hi)/2;
        if(P.step(state,mid,params).p[2]>0)lo=mid;else hi=mid;
      }
      state=P.step(state,hi,params);
      break;
    }
    state=next;
  }
  return {seconds:state.t,x_cm:state.p[0]*100,height_cm:state.p[1]*100};
}
for(const aeroModel of ['A','B']){
  const params={...seed,aeroModel,angularVelocity:[omega*.9,omega*.25,omega*.33],wind:[.2,.03,-.1]};
  assert.deepEqual(fly(next,params),fly(worker.BallPhysics,params));
}
console.log(JSON.stringify({baseline:fly(old,seed),A:fly(next,seed),B:fly(next,{...seed,aeroModel:'B'}),workerParity:true},null,2));
