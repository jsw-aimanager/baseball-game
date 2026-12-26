// No packages or browser required. Node 18+, including Apple Silicon.
const fs=require("node:fs"),path=require("node:path"),read=name=>fs.readFileSync(path.join(__dirname,name),"utf8");
const html=read("index.html"),src=read("contact-core.js").split("\nif(typeof module")[0];
if(!html.includes(src))throw Error("HTML/core mismatch");
const D=JSON.parse(html.split("const D=")[1].split(",seams=")[0]);
const laboratory=require("./contact-core.js");
const P={cross: (a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],
advance(q,w,dt){const speed=Math.hypot(...w),angle=speed*dt/2,k=Math.sin(angle)/(speed||1),c=Math.cos(angle),u=w.map(x=>x*k),v=P.cross(u,q),r=u.map((x,i)=>x*q[3]+c*q[i]+v[i]);r.push(c*q[3]-u.reduce((s,x,i)=>s+x*q[i],0));const n=Math.hypot(...r);return r.map(x=>x/n)}};
const L=laboratory(D,P);
function checks(L){
 const {norm,cross,friction,events,add,mul}=L;
 const rad=cross([0,0,L.R],[0,0,34]),a=friction([.01,0,0],12,.5,.000125),b=friction([8,0,0],12,.5,.000125),c=friction([-8,0,0],12,.5,.000125);
 const rr=events([[0,1,0],[.001,0,0],[.0035,0,.001],[.004,1,0],[.006,0,0],[.009,0,.001]].map(([t,f,clearance])=>({t,contacts:f?[{}]:[],clearance})));
 const tests={radial:norm(rad)===0,stick:a.stick&&norm(a.ft)<6,slip:!b.stick&&norm(b.ft)<=6,mirror:norm(add(b.ft,c.ft))<1e-12,recontact:rr.release?.t===.006&&rr.recontacts===1,zeroMu:norm(friction([8,0,0],12,0,.000125).ft)===0};
 if(Object.values(tests).includes(false))throw Error(JSON.stringify(tests));return tests
}
function assess(L,opts,dt){
let r=L.run(opts,dt,.17),x=r.release,rows=r.rows,peaks={},cap=0,maxTau=0;
for(let s of rows)for(let c of s.contacts){let ft=L.norm(c.ft);cap=Math.max(cap,ft-r.o.mu*c.N);maxTau=Math.max(maxTau,L.norm(c.tau));if(!peaks[c.id]||peaks[c.id].N<c.N)peaks[c.id]={...peaks[c.id],t:s.t,N:c.N};if(!peaks[c.id].shear||peaks[c.id].shear<ft){peaks[c.id].shear=ft;peaks[c.id].at=s.t}}
return {opts,dt,support:r.supported,driftMM:r.drift*1000,initialOverlapMM:Math.max(0,-rows[0].clearance-r.o.skin)*1000,maxOverlapMM:1000*r.maxOverlap,last:rows.filter(r=>r.contacts.length).at(-1)?.contacts.map(c=>c.id),release:x?.t,v:x?.v,w:x?.w,rpm:x?L.norm(x.w)*30/Math.PI:null,recontacts:r.recontacts,work:r.work,loss:r.loss,residual:r.residual,pError:r.linearError,lError:r.angularError,cap,maxTau,peaks}
}
const start=performance.now(),cases=process.argv[2]?JSON.parse(read(process.argv[2])):[{opts:{},dt:.000125}];
let results=cases.map(({opts,dt})=>{if(!(dt>=.00001&&dt<=.001))throw Error("invalid dt");return assess(L,opts,dt)});
console.log(JSON.stringify({platform:process.platform,arch:process.arch,node:process.version,checks:checks(L),ms:performance.now()-start,results},null,2));