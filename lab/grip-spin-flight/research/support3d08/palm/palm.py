# python3 -B palm.py MODE (1 boost, 2 combined)
import math as m,json,sys,platform
pi=m.pi
DATA={'index':{'m':[.0175913833333,.00890803333333,.00705109166667],'L':[.04478,.02482,.02628],'I':[3.4056882762e-6,6.7293968819e-7,5.33412082673e-7],'ext':[25.7,13.7,6.0],'flex':[86.,97.2,81.6],'q0':[20.,35.,20.]},'middle':{'m':[.0197721333333,.00847188333333,.00771853333333],'L':[.05532,.02860,.02606],'I':[5.51902674109e-6,7.46731859459e-7,5.91009674237e-7],'ext':[24.7,15.6,8.4],'flex':[86.6,96.2,84.5],'q0':[25.,30.,25.]}}
K=[.08,.035,.015];Kd=[.003,.0008,.00018];dam=[.0004,.00013,.00004];ks=[.12,.08,.03];cap=[.06,.03,.02]
R=.0366;rp=.006;mb=.145;Ib=.4*mb*R**2;k=3000.;c=.6;rad=pi/180
def dot(a,b):return (a.conjugate()*b).real
def cr(a,b):return (a.conjugate()*b).imag
def vec(q,D,sign):
 a=0;out=[]
 for l,x in zip(D["L"],q):
  a+=x;out.append(l*complex(sign*m.sin(a),-m.cos(a)))
 return out
def simulate(case,dt):
 mu=.65 if case else 0
 fingers=[];y=[]
 for i in range(2):
  d=DATA["middle" if i or case==2 else "index"];sign=-1 if not i and case==2 else 1
  q=[a*rad for a in d["q0"]]
  base=(R+rp+.0002)*complex(i-.5,m.sqrt(.75))-sum(vec(q,d,sign))
  fingers.append((d,sign,q,base));y+=q+[0.]*3
 y+=[0.]*21
 pivot=(fingers[0][3]+fingers[1][3])/2
 boost=.2-.1j if mode==1 else 0j
 driveA=.5j if mode==2 else 0j
 alpha=2. if mode==2 else 0.
 y[14:16]=[boost.real,boost.imag]
 active=[False,False];events=[[],[]];ext=0j
 def rhs(t,y):
  b=complex(*y[12:14]);v=complex(*y[14:16]);om=y[17]
  angle=.5*alpha*t*t;W=alpha*t;rot=complex(m.cos(angle),m.sin(angle))
  origin=pivot+boost*t+driveA*t*t/2;speed=boost+driveA*t
  baseWork=velerr=0.
  A=min(1,max(0,(t-.02)/.11));blend=A**3*(10+A*(-15+6*A));rate=30*A*A*(A-1)**2/.11
  F=0j;tau=0.;P=mb*v;L=mb*cr(b,v)+Ib*om;E=(mb*abs(v)**2+Ib*om**2)/2
  support=0j;reaction=power=visc=normal=fric=bad=rom=0.;dy=[];contacts=[];sd=[]
  for i,(D,sg,q0,base) in enumerate(fingers):
   q=y[6*i:6*i+3];u=y[6*i+3:6*i+6];mass=D["m"];I=D["I"]
   arm=rot*(base-pivot);base=origin+arm;bv=speed+1j*W*arm
   links=[rot*r for r in vec(q,D,sg)];omega=W;p=base;vel=bv;acc=driveA+(1j*alpha-W*W)*arm;orig=[];com=[]
   for j,r in enumerate(links):
    omega+=sg*u[j];orig.append(p);vr=1j*omega*r;ar=(1j*alpha-omega**2)*r
    a=p+r/2;av=vel+vr/2
    com.append((a,acc+ar/2))
    E+=(mass[j]*abs(av)**2+I[j]*omega**2)/2
    P+=mass[j]*av;L+=mass[j]*cr(a,av)+I[j]*omega
    p+=r;vel+=vr;acc+=ar
   n=(p-b)/abs(p-b);g=abs(p-b)-R-rp;cp=b+R*n
   vn=dot(n,vel-v);vt=cr(n,vel+1j*omega*(cp-p)-v)-R*om
   s=-g if active[i] else y[18+i]
   N=k*s-c*vn if active[i] else 0.
   T=-mu*N*m.tanh(vt/.01);force=n*complex(N,T)
   sd.append(-vn if active[i] else -k*s/c)
   F-=force;tau-=R*T
   normal+=c*sd[-1]**2;fric-=T*vt;E+=k*s*s/2
   J=[sg*cr(cp-o,force) for o in orig]
   rigid=speed+1j*W*(cp-origin)
   velerr=max(velerr,abs(vel+1j*omega*(cp-p)-rigid-1j*sum((cp-O)*du for O,du in zip(orig,u))))
   bad=max(bad,abs(sum(a*d for a,d in zip(u,J))-dot(force,vel+1j*omega*(cp-p)-rigid)),abs(T)-mu*N,T*vt,-N)
   contacts.append([g,s,g+s,N,T,vt,m.atan2(n.imag,n.real)-y[16],p.real,p.imag,*J])
   mat=[[0.]*3 for _ in range(3)];rhsq=[]
   for j in range(3):
    low=(-D["ext"][j]+5)*rad;high=(D["flex"][j]-5)*rad
    dq=min(0,q[j]-low)+max(0,q[j]-high);rom=max(rom,abs(dq)/rad-5)
    motor=max(-cap[j],min(cap[j],K[j]*((1-blend)*q0[j]-q[j])+Kd[j]*(-rate*q0[j]-u[j])))
    power+=motor*u[j];visc+=dam[j]*u[j]**2;E+=ks[j]*dq*dq/2
    drive=motor-ks[j]*dq-dam[j]*u[j]
    if j==0:reaction+=sg*drive;baseWork+=W*sg*drive
    rhsq.append(drive+J[j])
   for j,(a,ab) in enumerate(com):
    for l in range(j+1):
     rhsq[l]-=sg*(mass[j]*cr(a-orig[l],ab)+I[j]*alpha)
     for h in range(j+1):mat[l][h]+=mass[j]*dot(a-orig[l],a-orig[h])+I[j]
   (aa,ab,ac),(_,bb,bc),(_,_,cc)=mat
   l=ab/aa;r=ac/aa;B=bb-ab*l;C=bc-ac*l
   Y=rhsq[1]-l*rhsq[0];Z=rhsq[2]-r*rhsq[0]
   z=(Z-Y*C/B)/(cc-ac*r-C*C/B);yy=(Y-C*z)/B
   du=[(rhsq[0]-ab*yy-ac*z)/aa,yy,z];dy+=u+du
   reactionF=-force
   for j,(a,ab) in enumerate(com):
    reactionF+=mass[j]*(ab+1j*sg*sum(du[l]*(a-orig[l]) for l in range(j+1)))
   baseWork+=dot(bv,reactionF)
   support+=reactionF;reaction+=cr(base,reactionF)
  total=F+ext
  dy += [v.real,v.imag,total.real/mb,total.imag/mb,om,tau/Ib]+sd+[power,visc,normal,fric,baseWork+dot(ext,v),(support+ext).real,(support+ext).imag,reaction+cr(b,ext),total.real,total.imag,tau,contacts[0][3],contacts[1][3]]
  return dy,contacts,(E,P,L,rom,bad,velerr)
 E0,P0,L0=rhs(0,y)[2][:3];trace=[];bearing=[];t=0.;peak=[0.]*10
 def step(h):
  def move(k,r):return [a+b*r for a,b in zip(y,k)]
  k2=rhs(t+h/2,move(k1,h/2))[0];k3=rhs(t+h/2,move(k2,h/2))[0];k4=rhs(t+h,move(k3,h))[0]
  return [a+h*(b+2*d+2*e+f)/6 for a,b,d,e,f in zip(y,k1,k2,k3,k4)]
 for ix in range(round(.25/dt)+1):
  ext=complex(.5,m.sqrt(.75))*(-5 if .080<=ix*dt<.084 else 10 if .090<=ix*dt<.094 else 0) if case==3 else 0j
  while (ix+1)*dt-t>1e-14:
   k1,cs,(E,P,L,rom,bad,velerr)=rhs(t,y)
   gap=min(a[2] for a in cs)
   errors=[abs(E+y[21]+y[22]+y[23]-y[20]-y[24]-E0),max(abs(P-P0-complex(*y[25:27])),abs(mb*(complex(*y[14:16])-boost)-complex(*y[28:30]))),max(abs(L-L0-y[27]),abs(Ib*y[17]-y[30])),rom,bad,-gap,max(a[1] for a in cs),max([0]+[a[3] for a in cs if a[2]>1e-12]),max(a[3] for a in cs),velerr]
   peak=list(map(max,peak,errors))
   bearing.append([t,cs[0][6],cs[1][6]])
   if ix%round(.005/dt)==0 or any(ee and ee[-1]==t for ee in events):trace.append([t,y,cs,errors])
   if ix==round(.25/dt):break
   h=(ix+1)*dt-t;yn=step(h);ends=rhs(t+h,yn)[1]
   roots=[]
   for i in range(2):
    idx=3 if active[i] else 2
    if ends[i][idx]<0:
     lo=0.;hi=h
     for _ in range(38):
      mid=(lo+hi)/2
      if rhs(t+mid,step(mid))[1][i][idx]<0:hi=mid
      else:lo=mid
     roots.append((hi,i))
   if roots:h=min(roots)[0];yn=step(h)
   t+=h;y=yn
   for r,i in roots:
    if r-h<1e-13:active[i]=not active[i];events[i].append(t)
   if sum(map(len,events))>60:raise ValueError("chatter")
 stop=max((e[-1] for e in events if e),default=.25)
 marker=[]
 for j in [1,2]:
  vals=[37*m.remainder(b[j]-a[j],2*pi)*max(0,min(stop,b[0])-max(stop-.008,a[0]))/(b[0]-a[0]) for a,b in zip(bearing,bearing[1:]) if b[0]>a[0] and b[0]>stop-.008]
  marker.extend([sum(vals),sum(map(abs,vals))])
 count=list(map(len,events))
 checks=dict(velocity=peak[9]<1e-10,balance=max(peak[1:3])<1e-10 and peak[0]<1e-9,contact=peak[4]<1e-10 and peak[5]<=1e-12 and peak[6]<=.0015 and peak[7]==0,rom=peak[3]==0,loss=min(y[21:24])>=0,release=t-stop>=.020 and min(count)>=2 and not any(active),reentry=(max(count)>=4 if case==3 else max(count)==2),spin=abs(y[17])<1e-10 if case in (0,2) else abs(y[17])>=.1,order=min(count)>0 and (abs(events[0][-1]-events[1][-1])<1e-10 if case==2 else abs(events[0][-1]-events[1][-1])>1e-10))
 return dict(us=dt*1e6,events=events,peak=peak,free_ms=0 if any(active) else (t-stop)*1000,J=y[31:],speed=abs(complex(*y[14:16])),spin=y[17],work=y[20:25],marker=None if any(active) else marker,checks=checks,trace=trace)
case=1;mode=int(sys.argv[1])
rows=[simulate(case,dt*1e-6) for dt in (125,62.5,31.25)]
a,b=rows[-2:]
events=max([abs(x-y) for u,v in zip(a["events"],b["events"]) for x,y in zip(u,v)]+[0]) if list(map(len,a["events"]))==list(map(len,b["events"])) else 1
rel=lambda x,y:abs(x/y-1) if y else abs(x)
spin=rel(a["spin"],b["spin"]) if case in (1,3) else abs(a["spin"]-b["spin"])
speed=rel(a["speed"],b["speed"])
J=max(map(rel,a["J"],b["J"]))
marker=float("inf") if not a["marker"] or not b["marker"] else max(abs(x-y) for x,y in zip(a["marker"],b["marker"]))
print(json.dumps(dict(mode=mode,machine=platform.machine(),python=platform.python_version(),rows=rows,convergence=[events,spin,speed,J,marker if m.isfinite(marker) else None],converged=events<1e-5 and spin<(.001 if case in (1,3) else 1e-10) and speed<.05 and J<.001 and marker<.01)))
