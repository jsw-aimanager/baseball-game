/* Fingertip impulse sandbox; SI, ideal solid sphere. Not a calibrated release model. */
(function(root){
 'use strict';
 const mul=(x,k)=>x.map(a=>a*k);
 const add=(x,y)=>x.map((a,i)=>a+y[i]);
 const dot=(x,y)=>x.reduce((s,a,i)=>s+a*y[i],0);
 const cross=(x,y)=>[x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0]];
 const length=x=>Math.hypot(...x);
 const v3=x=>Array.isArray(x)&&x.length===3&&x.every(Number.isFinite);
 const normal=x=>{const n=length(x);return n>1e-12?mul(x,1/n):[0,0,0]};
 function finiteIn(v,a,b,name){
   if(!Number.isFinite(v)||v<a||v>b)throw new RangeError(name+' 범위 오류');
   return v;
 }
 /**
  * Contact normal n points out of the ball. Each pressure force points inward (-n).
  * direction describes the requested shear direction on the ball, projected onto its tangent plane.
  * A signed tangentialForce allows reverse shear. gapMm comes from the actual collision query;
  * missing or out-of-band contacts deliver zero impulse. Positive-gap weighting is an
  * uncalibrated soft-pad proxy, not measured deformation. dt is a rectangular pulse approximation.
  * v/w are pre-pulse center/angular velocity; p/q are unchanged at this instantaneous event.
  */
 function resolve({v,w=[0,0,0],p,q,mass=.145,radius=.0366,dt=.005,mu=.55,contacts=[],minGapMm=-.35,maxGapMm=1}){
   if(!v3(v)||!v3(w)||(p!==undefined&&!v3(p))||(q!==undefined&&(!Array.isArray(q)||q.length!==4||!q.every(Number.isFinite))))
     throw new TypeError('릴리스 위치·속도·회전 입력 오류');
   finiteIn(mass,.001,2,'질량');finiteIn(radius,.001,.3,'반경');
   finiteIn(dt,0,.025,'접촉 시간');finiteIn(mu,0,3,'마찰계수');
   finiteIn(minGapMm,-2,0,'관통 허용값');finiteIn(maxGapMm,0,4,'접촉 허용값');
   if(!Array.isArray(contacts)||contacts.length>8)throw new TypeError('손가락 접촉 입력 오류');
   const I=.4*mass*radius*radius;
   let J=[0,0,0], L=[0,0,0], active=0;
   const details=contacts.map(c=>{
     const {id,normal:n0,direction,gapMm,normalForce=0,tangentialForce=0}=c;
     finiteIn(normalForce,0,250,'손가락 수직력');finiteIn(tangentialForce,-250,250,'손가락 접선력');
     const valid=v3(n0)&&length(n0)>1e-12&&v3(direction), gap=Number.isFinite(gapMm);
     const status=!valid||!gap?'unknown':gapMm<minGapMm?'penetration':gapMm<=0?'contact':gapMm>=maxGapMm?'hover':'proxy';
     if(status!=='contact'&&status!=='proxy')return {id,status,proximityWeight:0,active:false,gapMm:gap?gapMm:null,force:[0,0,0],impulse:[0,0,0],angularImpulse:[0,0,0],appliedTangentialForce:0};
     const n=normal(n0), r=mul(n,radius);
     const tang=normal(add(direction,mul(n,-dot(direction,n))));
     const hasShear=length(tang)>0;
     const limited=hasShear?Math.max(-mu*normalForce,Math.min(mu*normalForce,tangentialForce)):0;
     const t=status==='proxy'?(maxGapMm-gapMm)/maxGapMm:1;
     const proximityWeight=t*t*(3-2*t);
     const appliedTangentialForce=limited*proximityWeight;
     const appliedNormalForce=normalForce*proximityWeight;
     const force=add(mul(n,-appliedNormalForce),mul(tang,appliedTangentialForce));
     const impulse=mul(force,dt);
     // radial pressure has exactly zero torque; only the shearing force contributes.
     const angularImpulse=cross(r,mul(tang,appliedTangentialForce*dt));
     J=add(J,impulse); L=add(L,angularImpulse);
     const isActive=dt>0&&appliedNormalForce>0;
     if(isActive)active++;
     return {id,status,proximityWeight,active:isActive,gapMm,normal:n,r,force,impulse,angularImpulse,appliedNormalForce,appliedTangentialForce,saturated:hasShear&&Math.abs(limited)<Math.abs(tangentialForce)};
   });
   const deltaV=mul(J,1/mass),deltaW=mul(L,1/I);
   const outW=add(w,deltaW);
   return {p:p&&[...p],q:q&&[...q],v:add(v,deltaV),w:outW,deltaV,deltaW,rpm:length(outW)*30/Math.PI,axis:normal(outW),active,contacts:details,impulse:J,angularImpulse:L,inertia:I};
 }
 root.ReleaseContact=Object.freeze({resolve});
})(typeof window==='undefined'?globalThis:window);
