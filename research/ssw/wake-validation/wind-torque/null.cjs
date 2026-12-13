// Synthetic unit sphere. Equal area patches at +/-x and +/-y, spin along z.
// Opposite forces on antipodal patches. Each pair contributes zero net force.
const assert=require('node:assert/strict');
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a];
const add=(a,b)=>a.map((v,i)=>v+b[i]);
const twice=a=>add(a,a);
const X=[1,0,0],Y=[0,1,0];
console.log('case,seam_z,skin_z,Tx,Ty,Tz');
for(const [name,s,t,h] of [['A',1,2,1],['B',2,1,1],['C',1,2,-1]]){
 const a=[0,-s,h],b=[t,0,0];
 const seam=twice(cross(X,a)),skin=twice(cross(Y,b));
 const total=add(seam,skin);
 assert.equal(total[2],-6);
 assert.equal(total[1],-2*h);
 assert(Math.abs(Math.hypot(...a)**2+Math.hypot(...b)**2-6)<1e-12);
 console.log([name,seam[2],skin[2],...total].join(','));
}
