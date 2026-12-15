const fs=require('fs'),vm=require('vm'),html=fs.readFileSync(process.argv[2],'utf8'),c=vm.createContext({});c.window=c;
for(const b of [...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)].slice(0,2))vm.runInContext(b[2],c);
for(const [a,b] of [['function labKernel(','const Lab='],['function air03(){','function install03(']])vm.runInContext(html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a))),c);
const P=c.BallPhysics,L=c.labKernel(P,{R:P.R,M:P.MASS,I:.0000777}),A=c.air03(),rows=[];
for(const temp of [0,20,45])for(const rh of [0,50,100])for(const hpa of [650,1013.25,1100])for(const speed of [3,16,36,50])for(const mode of ['D','recovery']){
 const a=A.calc({...A.defaults,temp,rh,hpa,x:4,z:-3}),p={aeroModel:mode,sswMode:mode==='D'?'legacy':mode,drag:.34,seam:.07,seamOn:true,axis:0,gyro:0,rpm:1500,preset:'two',phase:30},v=[0,1,-speed],s={p:[0,1.7,0],v,q:P.initial(p),w:P.spin(p),t:0,distance:0,phase:'flight'};
 const x=L.step(s,{...p,...a}),y=L.step(s,{...p,air03:a});
 if(JSON.stringify(x)!==JSON.stringify(y)||!x.v.every(Number.isFinite))throw Error('field mismatch');
 rows.push({temp,rh,hpa,speed,mode,rho:a.rho,nu:a.nu,Re:2*P.R*Math.hypot(...v.map((n,i)=>n-a.wind[i]))/a.nu})
}
const invalid=[{rho:-1},{nu:0},{rho:Infinity}].map(p=>{try{L.sample([],0,p);return true}catch{return false}})
fs.writeFileSync('env-'+process.argv[2].split('/').pop()+'.json',JSON.stringify({rows,invalid}));console.log(rows.length,Math.min(...rows.map(x=>x.Re)),Math.max(...rows.map(x=>x.Re)),invalid)
