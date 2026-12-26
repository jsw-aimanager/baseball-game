# python3 -B impact.py > output.json
import math as m,json,platform,gzip,base64
M,P,R,k,c=.145,.05,.0366,15500.,28.
I=.4*M*R**2
a=1/M+1/P
b=a+R*R/I
alpha=c*a/2
w=m.sqrt(k*a-alpha**2)
# indentation = .5/w exp(-alpha t) sin(wt), stop at first k*d+c*d_dot=0
tc=m.atan2(c*w,c*alpha-k)/w
off=.0014/.5+tc
J=(.5-.5*m.exp(-alpha*tc)*(m.cos(w*tc)-alpha/w*m.sin(w*tc)))/a
def run(new,mu,dt):
 x,y,u,v=0.,R+.0014,2.5,-.5
 X,Y,U,V=0.,0.,0.,0.
 s=theta=om=t=0.
 jn=jt=heat=loss=support=0.
 E0=M*(u*u+v*v)/2
 L0=-M*y*u
 peak=pen=ghost=eg=pe=le=bad=roll=0.
 history=[];events=[];prior=False
 def record():
  history.append((t,m.atan2(Y-y,X-x)-theta,y-Y-R,s,om,x,y,X,Y,theta,u,v,U,V))
 record()
 for step in range(round(.025/dt)):
  end=(step+1)*dt
  while end-t>1e-14:
   h=end-t;g=y-Y-R;z=v-V
   if new:
    # Free gap g+z*t+s*exp(-k*t/c) is convex. Test its minimum even after separation.
    active=g+s<=1e-13 and k*s-c*z>1e-10
    if not active and z<k*s/c:
     H=h if z<=0 else min(h,c/k*m.log(k*s/(c*z)))
     if g+z*H+s*m.exp(-k*H/c)<-1e-14:
      low=0.
      for _ in range(48):
       midt=(low+H)/2
       if g+z*midt+s*m.exp(-k*midt/c)>0:low=midt
       else:H=midt
      h=H
    def mid(H):
     return (k*(s-z*H/2)-c*z)/(1+a*(c*H/2+k*H*H/4))
    def endforce(H):
     return k*(s-H*(z+a*mid(H)*H/2))-c*(z+a*mid(H)*H)
    if active and endforce(h)<=0:
     lo,hi=0.,h
     for _ in range(48):
      r=(lo+hi)/2
      if endforce(r)>0:lo=r
      else:hi=r
     h=hi
    N=mid(h) if active else 0.
   else:
    N=max(0.,k*(.0009-g)-c*z) if g<.0009 else 0.
   if (N>0)!=prior:
    prior=N>0;events.append((t,prior))
   gap=g+s
   if gap>1e-12:ghost=max(ghost,N)
   peak=max(peak,N)
   normal=N*h
   slip=u-U+om*R
   tang=-m.copysign(min(mu*normal,abs(slip)/b),slip)
   bad=max(bad,abs(tang)-mu*normal,tang*(slip+b*tang/2),-N)
   loss-=tang*(slip+b*tang/2)
   roll+=abs(slip+b*tang/2)*h
   jn+=normal;jt+=tang
   dx=h*(u+tang/(2*M));dy=h*(v+normal/(2*M))
   dX=h*(U-tang/(2*P));dY=h*(V-normal/(2*P))
   # pad reaction applied at ball bottom. External antirotation impulse balances it.
   support+=(x-X+(dx-dX)/2)*normal-(g+(dy-dY)/2)*tang
   if new:
    S=s-(dy-dY) if N else s*m.exp(-k*h/c)
    heat+=c*(S-s)**2/h if N else .5*k*(s*s-S*S)
    s=S
   elif N:heat+=c*z*z*h
   history[-1]+= (h,N,tang/h,gap)
   x+=dx;y+=dy;X+=dX;Y+=dY
   u+=tang/M;v+=normal/M;U-=tang/P;V-=normal/P
   theta+=h*(om+.5*R*tang/I);om+=R*tang/I
   t+=h
   pen=max(pen,-(y-Y-R+s))
   pe=max(pe,abs(M*(u-2.5)+P*U),abs(M*(v+.5)+P*V),abs(M*(v+.5)-jn),abs(M*(u-2.5)-jt))
   le=max(le,abs(I*om-R*jt),abs(M*(x*v-y*u)+P*(X*V-Y*U)+I*om-L0-support))
   E=(M*(u*u+v*v)+P*(U*U+V*V)+I*om*om+k*(s if new else max(0,.0009-(y-Y-R)))**2)/2
   eg=max(eg,abs(E+heat+loss-E0))
   record()
 stop=events[-1][0]
 angles=[]
 for q,r in zip(history,history[1:]):
  dur=max(0,min(stop,r[0])-max(stop-.008,q[0]))
  if dur:angles.append(37*dur/(r[0]-q[0])*m.remainder(r[1]-q[1],2*m.pi))
 out=dict(new=new,mu=mu,us=dt*1e6,events=events,ghost_N=ghost,penetration_m=pen,peak_N=peak,closure_P=pe,closure_L=le,frictionViolation=bad,normal_Ns=jn,tangent_Ns=jt,support_Nms=support,omega=om,normalLoss_J=heat,frictionLoss_J=loss,maxEnergyResidual_J=eg,stopError_us=(stop-off)*1e6,Jerr=abs(jn/J-1),signed_mm=sum(angles),absolute_mm=sum(map(abs,angles)),integratedSlip_mm=1000*roll)
 out["checks"]=len(events)==2 and ghost==0 and pen<=1e-12 and max(pe,le)<1e-10 and bad<1e-12 and loss>=0 and heat>=0 and eg<1e-9 and (mu>0 or om==0) and abs(out["stopError_us"])<10 and out["Jerr"]<.001
 return out,history
allrows=[];data=[];conv=[]
for new in [False,True]:
 for mu in [0.,.65]:
  for step in [125,62.5,31.25]:
   row,hist=run(new,mu,step*1e-6)
   allrows.append(row);data.append(hist)
  p,q=allrows[-2:]
  err=max(abs(p[f]-q[f]) for f in ["signed_mm","absolute_mm"])
  spin=abs(p["omega"]/q["omega"]-1) if mu else 0
  conv.append(dict(new=new,mu=mu,marker_mm=err,spin_relative=spin,checks=err<.01 and spin<.001))
print(json.dumps(dict(machine=platform.machine(),python=platform.python_version(),off=off,J=J,results=allrows,conv=conv,columns="SI t markerAngleMinusTheta g0 compression omega x y padX padY theta vx vy padVx padVy [next_h stepMeanOrControlN stepT deformedGap]",trace_gz_b64=[base64.b64encode(gzip.compress(json.dumps(d).encode(),mtime=0)).decode() for d in data])))
