// Sphere/plane contact. Coefficients below are game assumptions, not measured turf/dirt.
(()=>{const R=.0366,M=.145,I=.4*M*R*R,add=(a,b)=>a.map((x,i)=>x+b[i]),mul=(a,s)=>a.map(x=>x*s),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>Math.hypot(...a);
function energy(v,w){return .5*M*dot(v,v)+.5*I*dot(w,w)}
function hit(v,w,n,e=.48,mu=.32,support=0){const before=energy(v,w),r=mul(n,-R),u=add(v,cross(w,r)),vn=dot(v,n),jn=vn<0?-(1+e)*vn*M:0;const t=add(u,mul(n,-dot(u,n))),speed=norm(t);let jt=speed?mul(t,-Math.min(speed/(1/M+R*R/I),mu*(jn+support))/speed):[0,0,0];const impulse=add(mul(n,jn),jt);v=add(v,mul(impulse,1/M));w=add(w,mul(cross(r,jt),1/I));const after=energy(v,w);if(after>before+1e-10){const k=Math.sqrt(before/after);v=mul(v,k);w=mul(w,k)}return {v,w,slip:norm(add(v,cross(w,r))),energy:energy(v,w)}}
function roll(v,w,h){let r=hit(v,w,[0,1,0],0,.32,M*9.80665*h);r.v[1]=0;const k=Math.exp(-1.8*h);r.v=mul(r.v,k);r.w=mul(r.w,k);if(norm(r.v)<.035&&norm(r.w)<1.2){r.v=[0,0,0];r.w=[0,0,0];r.phase='rest'}else r.phase=r.slip<.03?'rolling':'sliding';return r}
window.SphereContact={hit,roll,energy,R,M,I};})();
