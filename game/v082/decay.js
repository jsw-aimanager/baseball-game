// Shared airborne rotation model. Nagaoka 2019 Eq.16, Sakamoto 2011 moment convention.
const TAU=2*Math.PI;
function spinLossRate(v,w,air){
 const speed=P.length(P.add(v,P.scale(air.wind??[0,0,0],-1)));
 const N=P.length(w)/TAU,d=2*P.R;
 if(speed<1e-6||N<1e-6)return 0;
 const S=Math.PI*d*N/speed;
 // Conservative validity guard, not a physical transition. No extrapolation into knuckle regime.
 const smooth=x=>{const t=Math.min(1,Math.max(0,x));return t*t*(3-2*t)};
 const support=smooth((S-.09)/.02)*smooth((.30-S)/.01);
 const cm=Math.min(0,.0223*S*S-.0205*S+.0015);
 return TAU*(5/8)*1.225*d/P.MASS*speed*speed*cm*support;
}
function spinStep(s,h,air){
 if(air.spinDecay!==true||P.length(air.angularVelocity)<1e-9)return P.step(s,h,air);
 const axis=P.unit(air.angularVelocity),mag=P.length(s.w??air.angularVelocity);
 const a=(v,q,w)=>P.scale(P.forces(v,q,{...air,angularVelocity:w}).total,1/P.MASS);
 const stage=(v,f,dt,n,k)=>{
  const n1=Math.max(0,n+k*dt),w=P.scale(axis,n1);
  return point(P.add(v,P.scale(f,dt)),P.advance(s.q,w,dt),n1,w);
 };
 const point=(v,q,n,w)=>({v,n,a:a(v,q,w),k:spinLossRate(v,w,air)});
 const e1=point(s.v,s.q,mag,P.scale(axis,mag));
 const e2=stage(s.v,e1.a,h/2,mag,e1.k);
 const e3=stage(s.v,e2.a,h/2,mag,e2.k);
 const e4=stage(s.v,e3.a,h,mag,e3.k);
 const weight=(u,v,x,y)=>(u+2*v+2*x+y)/6;
 const vector=key=>e1[key].map((n,i)=>weight(n,e2[key][i],e3[key][i],e4[key][i]));
 const n=Math.max(0,mag+h*weight(e1.k,e2.k,e3.k,e4.k));
 const mean=weight(e1.n,e2.n,e3.n,e4.n);
 return {t:s.t+h,p:P.add(s.p,P.scale(vector('v'),h)),v:P.add(s.v,P.scale(vector('a'),h)),
  q:P.advance(s.q,P.scale(axis,mean),h),w:P.scale(axis,n),spinPhaseRad:(s.spinPhaseRad??0)+mean*h,
  distance:s.distance+h*weight(...[e1,e2,e3,e4].map(e=>P.length(e.v)))};
}

