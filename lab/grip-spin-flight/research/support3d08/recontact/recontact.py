# python3 -B recontact.py > result.json
import cmath,math as m,json,base64,gzip,platform
M,R,k,c=.145,.0366,15500.,28.
I=.4*M*R**2
ii=range(2)
def cross(a,b):return (a.conjugate()*b).imag
def dot(a,b):return (a.conjugate()*b).real
def analytic(a,v,g):
 d=c*a/2;w=m.sqrt(k*a-d*d)
 t=m.atan2(c*w,c*d-k)/w
 return (g/v+t,v*(1-m.exp(-d*t)*(m.cos(w*t)-d/w*m.sin(w*t)))/a)
def run(new,asym,mu,dt):
 n=[1,1j];p=[.05,.04 if asym else .05]
 g0=[.005,.0044 if asym else .005];speed=[.5,.4 if asym else .5]
 V=[.5+2.5j,(-2+.4j if asym else 2.5+.5j)]
 X=[-(R+g0[i])*n[i]-1j*n[i]*cross(n[i],V[i])*g0[i]/speed[i] for i in ii]
 x=v=0j;w=t=theta=support=0.
 s=[0.,0.];ev=[[],[]];active=[False]*2
 heat=[0.,0.];loss=[0.,0.];J=[0.,0.];mom=[0.,0.];peak=[0.,0.]
 def P():return M*v+sum(p[i]*V[i] for i in ii)
 def L():return M*cross(x,v)+I*w+sum(p[i]*cross(X[i],V[i]) for i in ii)
 def E():return (M*abs(v)**2+I*w*w+sum(p[i]*abs(V[i])**2+k*(s[i] if new else max(0,.0009-dot(n[i],x-X[i])+R))**2 for i in ii))/2
 p0=P();l0=L();e0=E()
 maxP=maxL=maxE=pen=ghost=bad=both=0.;net=0j
 history=[];driveJ=driveL=work=0.
 for step in range(round(.032/dt)):
  while (step+1)*dt-t>1e-14:
   h=(step+1)*dt-t
   drive=25. if round(.019/dt)<=step<round(.020/dt) else 0.
   g=[dot(n[i],x-X[i])-R for i in ii]
   z=[dot(n[i],v-V[i]) for i in ii]
   slip=[cross(n[i],v-V[i])-w*R for i in ii]
   f=[-m.copysign(mu,u) for u in slip]
   direction=[n[i]*(1+1j*f[i]) for i in ii]
   A=[[dot(n[i],direction[j])/M+(1/p[i] if i==j else 0.) for j in ii] for i in ii]
   def solve(H):
    B=H*(c/2+k*H/4)
    u,y=[k*s[i]-(c+k*H/2)*z[i] if active[i] else 0. for i in ii]
    a,b,d,e=[float(i==j)+B*A[i][j]*active[i] for i in ii for j in ii]
    det=a*e-b*d
    N=[(u*e-y*b)/det,(y*a-u*d)/det]
    end=[]
    for i in ii:
     dv=H*sum(A[i][j]*N[j] for j in ii)
     D=H*(z[i]+dv/2)
     end.append(k*(s[i]-D)-c*(z[i]+dv) if active[i] else g[i]+D+s[i]*m.exp(-k*H/c))
    return N,end
   flip=[]
   if new:
    # Locate earliest zero of force or free gap within each smooth branch.
    roots=[]
    for i in ii:
     for part in (.5,1.):
      hi=h*part
      if solve(hi)[1][i]<(1e-10 if active[i] else 1e-14):
       lo=0.
       for _ in range(45):
        r=(lo+hi)/2
        if solve(r)[1][i]<0:hi=r
        else:lo=r
       roots.append((hi,i));break
    if roots:
     h=min(roots)[0];flip=[i for r,i in roots if r-h<1e-13]
    N=solve(h)[0]
   else:
    N=[max(0,k*(.0009-g[i])-c*z[i]) if g[i]<.0009 else 0. for i in ii]
    for i in ii:
     if (N[i]>0)!=active[i]:active[i]=not active[i];ev[i].append(t)
   assert h>0 and (not drive or not any(N))
   if min(N)>0:both+=h
   F=[N[i]*direction[i] for i in ii]
   dv=h*sum(F)/M;dw=-R*h*sum(f[i]*N[i] for i in ii)/I
   dx=h*(v+dv/2);net+=h*sum(F)
   history.append([t,h,x.real,x.imag,v.real,v.imag,theta,w]+[[X[i].real,X[i].imag,V[i].real,V[i].imag,g[i],s[i],g[i]+s[i],N[i],N[i]*f[i],slip[i],cmath.phase(X[i]-x)-theta] for i in ii])
   for i in ii:
    dV=h*((drive if i==0 else 0)-F[i])/p[i];dX=h*(V[i]+dV/2)
    if i==0:
     driveJ+=drive*h;driveL+=cross(X[i]+dX/2,drive*h);work+=drive*dX.real
    ds=dot(n[i],dx-dX);endSlip=slip[i]+cross(n[i],dv-dV)-R*dw
    power=N[i]*f[i]*(slip[i]+endSlip)/2
    bad=max(bad,-N[i],power,abs(N[i]*f[i])-mu*N[i],-slip[i]*endSlip if N[i]>0 else 0)
    loss[i]-=power*h;J[i]+=h*N[i];mom[i]-=R*h*N[i]*f[i];peak[i]=max(peak[i],N[i])
    if g[i]+s[i]>1e-12:ghost=max(ghost,N[i])
    if new:
     S=s[i]-ds if active[i] else s[i]*m.exp(-k*h/c)
     heat[i]+=c*ds**2/h if active[i] else k*(s[i]**2-S*S)/2
     s[i]=S
    elif N[i]:heat[i]+=c*z[i]**2*h
    support+=h*cross(x-X[i]+(dx-dX)/2-R*n[i],F[i])
    X[i]+=dX;V[i]+=dV
    pen=max(pen,-g[i]-ds-s[i])
   x+=dx;v+=dv;theta+=h*(w+dw/2);w+=dw;t+=h
   for i in flip:active[i]=not active[i];ev[i].append(t)
   maxP=max(maxP,abs(P()-p0-driveJ),abs(M*v-net))
   maxL=max(maxL,abs(L()-l0-support-driveL),abs(I*w-sum(mom)))
   maxE=max(maxE,abs(E()+sum(heat)+sum(loss)-e0-work))
 stop=max(q[-1] for q in ev)
 metrics=[]
 for i in ii:
  signed=absolute=path=0.
  for a,b in zip(history,history[1:]):
   t0,h=a[:2];dur=max(0,min(stop,t0+h)-max(t0,stop-.008))
   q,r=a[8+i],b[8+i]
   ds=37*m.remainder(r[-1]-q[-1],2*m.pi)*dur/h
   signed+=ds;absolute+=abs(ds)
   if q[7]>0:path+=1000*dur*abs(q[9]+r[9])/2
  metrics.append([signed,absolute,path])
 exact=reference(mu)
 j2=sum(r[1]*r[8][7] for r in history if r[0]>.018)
 js=[J[0]-j2,J[1],j2]
 correct=[len(q) for q in ev]==[4,2]
 terr=max(abs(u-v) for a,b in zip(ev,exact["events"]) for u,v in zip(a,b)) if correct else 1
 err=max(abs(u/v-1) for u,v in zip(js,exact["J"]))
 spin=abs(w/exact["w"]-1) if mu else abs(w)
 pulse=[r for r in history if r[0]>.018 and r[8][7]>0]
 gaps=[r[8][6] for r in history if ev[0][1]<=r[0]<.020]
 out=dict(new=new,mu=mu,us=dt*1e6,events=ev,J=js,normalPeak=peak,secondPeak=max((r[8][7] for r in pulse),default=0),gapBefore=max(gaps),reentryGap=pulse[0][8][6] if pulse else None,angular=mom,w=w,loss=loss,heat=heat,slip_mm=metrics,reference=exact,ghost=ghost,pen=pen,P=maxP,L=maxL,E=maxE,bad=bad,drive=[driveJ,driveL,work],support=support,eventErr_us=terr*1e6,Jerr=err,spinErr=spin)
 out["checks"]=correct and max(gaps)>0 and terr<1e-5 and err<.001 and spin<(.001 if mu else 1e-10) and ghost==0 and pen<=1e-12 and max(maxP,maxL)<1e-10 and maxE<1e-9 and bad<1e-12 and min(loss+heat)>=0
 return out,history
def reference(mu):
 # Exact damped branch, d(0)=d0, d_dot(0)=u. First root of k*d+c*d_dot
 def hit(a,d0,u):
  b=c*a/2;freq=m.sqrt(k*a-b*b)
  B=(u+b*d0)/freq;C=-freq*d0-b*B
  t=m.atan2(k*d0+c*u,-(k*B+c*C))/freq
  co=m.cos(freq*t);si=m.sin(freq*t);scale=m.exp(-b*t)
  d=scale*(d0*co+B*si);out=-scale*(u*co+C*si)
  return t,d,out,(out+u)/a
 h,d,z,j=hit(20+(1+mu)/M,0,.5)
 t1=.010+h
 def recovery(t):return d*m.exp(-(t-t1)*k/c)
 def gap(t):return -d+z*(t-t1)-.5*(t-.0195)+recovery(t)
 lo=.020;hi=.032
 assert gap(lo)>0>gap(hi)
 for _ in range(60):
  q=(lo+hi)/2
  if gap(q)>0:lo=q
  else:hi=q
 h2,_,_,j2=hit(20+1/M,recovery(hi),.5-z)
 return dict(events=[[.010,t1,hi,hi+h2],[.010,t1]],J=[j,j,j2],w=-R*mu*j2/I,reentryCompression=recovery(hi))
results=[];traces=[];checks=[]
import sys
for new in [bool(int(sys.argv[1]))]:
 for mu in [0.,.65]:
  for us in [125,62.5,31.25]:
   row,h=run(new,False,mu,us*1e-6)
   results.append(row)
   traces.append(base64.b64encode(gzip.compress(json.dumps(h,separators=(",",":")).encode(),mtime=0)).decode())
  a,b=results[-2:]
  marker=max(abs(a["slip_mm"][i][j]-b["slip_mm"][i][j]) for i in ii for j in ii)
  spin=abs(a["w"]/b["w"]-1) if mu and b["w"] else abs(a["w"]-b["w"])
  checks.append(dict(new=new,mu=mu,marker_mm=marker,spinDelta=spin,passed=all(r["checks"] for r in results[-3:]) and marker<.01 and spin<(.001 if mu else 1e-10)))
print(json.dumps(dict(platform=platform.machine(),python=platform.python_version(),results=results,checks=checks,traces=traces)))
