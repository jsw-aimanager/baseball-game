function laboratory(D,P){
const R=.0366,m=.145,I=.4*m*R*R,rad=Math.PI/180,X=[1,0,0],Y=[0,1,0],Z=[0,0,1],O=[0,0,0],g=[0,-9.80665,0];
const add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],mul=(a,k)=>[a[0]*k,a[1]*k,a[2]*k],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],norm=a=>Math.sqrt(dot(a,a)),unit=a=>mul(a,1/(norm(a)||1)),cross=P.cross;
const Q=(a,b)=>[...add(add(mul(b,a[3]),mul(a,b[3])),cross(a,b)),a[3]*b[3]-dot(a,b)],rot=(u,a)=>[...mul(u,Math.sin(a/2)),Math.cos(a/2)],turn=(q,v)=>add(v,mul(cross(q,add(cross(q,v),mul(v,q[3]))),2));
const smooth=x=>x<0?0:x>1?1:x*x*x*(10+x*(-15+6*x));
function hand(t,o){
 const fit=D.fit[o.preset],c=fit.controls,u=smooth((t-.055)/.134),a=-.90+o.arm*1.38*u,h=a+o.wrist*(smooth((t-.094)/.082)-.23)*.69,elbow=[0,1.27,.15*u],wrist=add(elbow,turn(rot(X,a),[0,.277,0])),q=rot(X,h);
 let B=D.b.map(()=>null);
 D.b.forEach(([n,j,parent,p],i)=>{
 if(!i){B[i]=[q,wrist];return}
 const thumb=n==='Thumb',k=n.toLowerCase(),open=smooth((t-o.open*.001-(thumb?-.011:n==='Middle'?.002:0))/.044);
 let f=({Ring:12,Pinky:14}[n]??c[k])+o[n], bend=fit.detail[k+['','','Pip','Dip'][j]]||0;
 if(thumb)bend+=[0,o.base||0,o.mid||0,o.tip||0][j];else if(n==='Index'||n==='Middle')bend+=[0,0,o.pip||0,o.dip||0][j];let r=rot(X,rad*(f*(thumb?[0,.12,.24,.23]:[0,.47,1,.73])[j]+bend)*(1-(thumb?smooth((t-o.open*.001-.013)/.045):open)*.92));
 if(thumb)r=Q(rot(Z,(f+(o.opp||0))*rad*[0,.60,.85,.32][j]*(1-open)),r);
 if(j===1&&!thumb)r=Q(rot(Z,n==='Index'?.11:n==='Middle'?-.03:0),r);
 let [b,v]=B[parent],z=Q(b,r);B[i]=[z,sub(add(v,turn(b,p)),turn(z,p))];
 });
 let mat=B.map(([q,v])=>[turn(q,X),turn(q,Y),turn(q,Z),v]);
 const verts=D.v.map(([[x,y,z],weights])=>{
 let l=0,r=0,s=0;for(let [i,w] of weights){let [a,b,c,d]=mat[i];l+=w*(a[0]*x+b[0]*y+c[0]*z+d[0]);r+=w*(a[1]*x+b[1]*y+c[1]*z+d[1]);s+=w*(a[2]*x+b[2]*y+c[2]*z+d[2])}return [l,r,s]});
 return {verts,elbow,wrist,q,center:add(wrist,turn(q,fit.after.center))};
}
function bary(p,a,b,c){
 const ab=sub(b,a),ac=sub(c,a),ap=sub(p,a),d1=dot(ab,ap),d2=dot(ac,ap);
 if(d1<=0&&d2<=0)return [1,0,0];
 const bp=sub(p,b),d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return [0,1,0];
 const vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0){let f=d1/(d1-d3);return [1-f,f,0]}
 const cp=sub(p,c),d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return [0,0,1];
 const vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0){let f=d2/(d2-d6);return [1-f,0,f]}
 const va=d3*d6-d5*d4;if(va<=0&&d4>=d3&&d5>=d6){let f=(d4-d3)/(d4-d3+d5-d6);return [0,1-f,f]}
 const s=1/(va+vb+vc);return [va*s,vb*s,vc*s];
}
function nearest(p,H){
 let A=H.verts,out={},broad=R+.012,inside=A.map(a=>dot(sub(a,p),sub(a,p))<broad*broad);
 for(let [i,j,k,n] of D.f){
 let a=A[i],b=A[j],c=A[k];
 if(!inside[i]&&!inside[j]&&!inside[k]){
 if(Math.min(a[1],b[1],c[1])>p[1]+broad||Math.max(a[1],b[1],c[1])<p[1]-broad||Math.min(a[2],b[2],c[2])>p[2]+broad||Math.max(a[2],b[2],c[2])<p[2]-broad||Math.min(a[0],b[0],c[0])>p[0]+broad||Math.max(a[0],b[0],c[0])<p[0]-broad)continue;
 }
 let [u,v,w]=bary(p,a,b,c),sample=T=>add(add(mul(T.verts[i],u),mul(T.verts[j],v)),mul(T.verts[k],w)),pt=sample(H),d=sub(p,pt),gap=norm(d)-R;
 if(!out[n]||out[n].gap>gap)out[n]={gap,pt,n:unit(d),sample};
 }return out
}
const defaults={base:18,opp:24,preset:'four',arm:1,wrist:1,open:117,mu:.65,skin:.0009,k:15500,damp:28,Index:.22,Middle:0,Ring:0,Pinky:0,Thumb:0,seam:0};
function friction(v,N,mu,dt,history=O,n=Y){
 const kt=18000,ct=24;
 const e=sub(history,mul(n,dot(history,n))),next=add(e,mul(v,dt)),trial=add(mul(next,-kt),mul(v,-ct)),stick=norm(trial)<=mu*N;
 const cap=N*mu,ft=stick?trial:mul(unit(trial),cap);
 return {ft,stick,next:mul(next,Math.min(1,cap/(kt*norm(next)||1)))} 
}
function events(rows){
 let lost=null,release=null,recontacts=0,seen=false;
 for(let r of rows){if(r.contacts.length){if(lost)recontacts++;seen=true;lost=release=null}
 else if(seen){lost??=r;if(r.t-lost.t>=.002&&r.clearance>lost.clearance+.0001&&r.clearance>.0002)release=lost}}
 return {release,recontacts}
}
function run(opts={},dt=.000125,end=.2){
 let o={...defaults,...opts},H=hand(0,o),p=add(H.center,opts.offset||O),v=O,w=O,c=D.fit[o.preset].controls,q=Q(H.q,Q(rot(Y,(c.yaw+o.seam)*rad),Q(rot(X,c.pitch*rad),rot(Z,c.roll*rad))));
 let memory={};const p0=p,rows=[],energy=()=>.5*m*dot(v,v)+.5*I*dot(w,w)-m*dot(g,p);
 let initial=energy(),work=0,loss=0,J=O,L=O,U=0;
 for(let i=0;i<=Math.round(end/dt);i++){
 let t=i*dt,T=t+dt<=.055&&o.open>=70?H:hand(t+dt,o),F=mul(g,m),torque=O,contacts=[],clearance=.012-o.skin,rate=0,diss=0;U=0;
 const nextMemory={};let stored=Object.values(memory).reduce((a,v)=>a+9000*dot(v,v),0);U+=stored;for(let [id,{gap,pt,n,sample}] of Object.entries(nearest(p,H))){
 let d=o.skin-gap;clearance=Math.min(clearance,-d);if(d<=0)continue;
 const r=mul(n,-R),surface=mul(sub(sample(T),pt),1/dt),rel=sub(add(v,cross(w,r)),surface),vn=dot(rel,n),vt=sub(rel,mul(n,vn)),N=Math.max(0,o.k*d-o.damp*vn);
 U+=.5*o.k*d*d;diss-=(N-o.k*d)*vn;
 if(N<=0)continue;
 const {ft,stick,next}=friction(vt,N,o.mu,dt,memory[id],n);nextMemory[id]=next;const force=add(mul(n,N),ft),tau=cross(r,force);
 F=add(F,force);torque=add(torque,tau);rate+=dot(force,surface);diss-=dot(ft,vt);
 contacts.push({id,pt,ballPoint:add(p,r),surface,gap,N,ft,force,tau,stick,slip:norm(vt)});
 }
 memory=nextMemory;diss+=(stored-Object.values(memory).reduce((a,v)=>a+9000*dot(v,v),0))/dt;
 if(!i)initial+=U;
 rows.push({t,p,q,v,w,F,torque,contacts,clearance,work,loss,energy:energy()+U,wrist:H.wrist,handQ:H.q,elbow:H.elbow});
 if(i===Math.round(end/dt))break;
 work+=rate*dt;loss+=diss*dt;J=add(J,mul(F,dt));L=add(L,mul(torque,dt));
 let v1=add(v,mul(F,dt/m)),w1=add(w,mul(torque,dt/I));
 p=add(p,mul(add(v,v1),dt*.5));q=P.advance(q,mul(add(w,w1),.5),dt);v=v1;w=w1;H=T;
 }
 for(let i=0;i<rows.length;i++){
 let r=rows[i],a=rows[Math.max(0,i-1)],b=rows[Math.min(rows.length-1,i+1)],h=b.t-a.t;
 r.wristV=mul(sub(b.wrist,a.wrist),1/h);r.handOmega=mul(Q(b.handQ,[-a.handQ[0],-a.handQ[1],-a.handQ[2],a.handQ[3]]),2/h)
 }
 const hold=rows.filter(r=>r.t<=.05),drift=Math.max(...hold.map(r=>norm(sub(r.p,p0)))),supported=drift<.002&&norm(hold.at(-1).v)<.05&&hold.every(r=>r.contacts.length>=2);
 return {o,dt,rows,...events(rows),supported,drift,work,loss,residual:energy()+U-initial-work+loss,linearError:norm(sub(mul(v,m),J)),angularError:norm(sub(mul(w,I),L)),maxOverlap:Math.max(0,...rows.map(r=>-r.clearance-o.skin))};
}
return {hand,run,defaults,norm,unit,add,sub,mul,cross,turn,rot,friction,events,nearest,R,m,I}
}
if(typeof module!=='undefined')module.exports=laboratory;
