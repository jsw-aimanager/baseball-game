'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const dir=process.argv[2] || __dirname+'/../../02-separation-model/model';
const read=name=>fs.readFileSync(dir+'/'+name,'utf8');
global.window=global;
for(const name of ['vendor/olb3-force.html.part','separation.js','vendor/physics.html.part'])
  vm.runInThisContext(read(name).replace(/^<script[^>]*>/,'').replace(/<\/script>\s*$/,''));
const P=global.BallPhysics;
const U=70*.44704, v=[0,0,-U], area=Math.PI*P.R**2;
const two=[-0.006841779144676097,-0.18396947410152825,0.9108735909806516,0.36934770056270194];
const {PI,sin,cos}=Math;
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const rms=a=>Math.sqrt(mean(a.map(x=>x*x)));
const cp=t=>1-2.25*sin(t)**2;
const tail=t=>(PI-t)/2+sin(2*t)/4;
const local=t=>SSWSeparation.integral(t)[1];

function integrate(t,mix){
  const n=t.length;
  const y=t.map(local);
  // Each pair trades pressure only downstream of both separation points.
  if(mix) for(let i=0;i<n;i++){
    const j=(i+n/24)%n;
    const d=.25*(cp(t[j])-cp(t[i]))*tail(Math.max(t[i],t[j]));
    y[i]+=d;
    y[j]-=d;
  }
  return -2*mean(y.map((v,i)=>v*sin(2*PI*i/n)));
}

function invisible(t){
  // Two pressure fields on a unit sphere. Add a second harmonic only in
  // the rear cap (145-175 degrees), downstream of every modeled separation.
  const n=t.length, a=[0,0,0], b=[0,0,0];
  let diff=0;
  for(let j=0;j<360;j++){
    const theta=(j+.5)*PI/360;
    const window=theta>145*PI/180 && theta<175*PI/180 ? sin(6*(theta-145*PI/180))**2 : 0;
    for(let i=0;i<n;i++){
      const phi=2*PI*i/n, p=cp(Math.min(theta,t[i]));
      const dp=.1*window*cos(2*phi);
      const normal=[sin(theta)*sin(phi),sin(theta)*cos(phi),-cos(theta)];
      const da=sin(theta)*(PI/360)*2*PI/n;
      diff+=dp*dp*da/(4*PI);
      for(let k=0;k<3;k++){
        a[k]-=p*normal[k]*da/PI;
        b[k]-=(p+dp)*normal[k]*da/PI;
      }
    }
  }
  const error=Math.max(...a.map((x,i)=>Math.abs(x-b[i])));
  assert.ok(diff>0 && error<1e-12);
  return [Math.sqrt(diff),error];
}

console.log('sectors,mode,rms_Cx,abs_peak_Cx,flips005,flips010,field_delta_Cp_rms,max_null_force_error');
for(const n of [24,48,96]){
  const params={angularVelocity:[50*PI/30,0,0],wind:[0,0,0],sswMode:'separation',
    seamOn:true,seamExperiment:true,seamHeightMm:.722,useOLB3:true,sswSectors:n,drag:.35};
  const paths=[[],[]];
  let check;
  for(let i=0;i<720;i++){
    const q=P.advance(two,[1,0,0],PI*i/360);
    const D=P.separation(v,q,params,true);
    const t=D.rows.map(r=>r.thetaDeg*PI/180), base=D.rows.map(r=>r.baselineDeg*PI/180);
    if(!i) check=invisible(t);
    for(let m=0;m<2;m++) paths[m].push(integrate(t,m)-integrate(base,m));
    assert.ok(Math.abs(paths[0][i]-D.force[0]/(.5*1.225*U*U*area))<1e-11);
  }
  paths.forEach((a,m)=>{
    function flips(eps){
      const s=a.filter(x=>Math.abs(x)>eps);
      return s.filter((x,i)=>x*s[(i+1)%s.length]<0).length;
    }
    console.log([n,m?'exchange':'local',rms(a).toFixed(8),Math.max(...a.map(Math.abs)).toFixed(8),
      flips(.005),flips(.010),check[0].toFixed(8),check[1].toExponential(2)].join(','));
  });
}
