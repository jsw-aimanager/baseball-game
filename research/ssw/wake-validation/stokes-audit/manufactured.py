"""Apply the surface postprocessor to exact creeping flow, no CFD or fitted data."""
import numpy as np,itertools,csv,sys
def field(x):
 r=np.linalg.norm(x,axis=-1,keepdims=True)
 k=1/r
 # R=U=mu=omega=1. Superpose translation along x and rotation about z.
 ux=np.array([1.,0,0])*(1-.75*k-.25*k**3)+.75*x*x[...,0:1]*k*k*(k**3-k)
 urot=np.cross([0,0,1],x)*k**3
 return np.concatenate([-1.5*x[...,0:1]*k**3,ux+urot],axis=-1)
def calc(D,N,order,interp):
 z=2*(np.arange(N)+.5)/N-1
 z,phi=np.meshgrid(z,np.arange(2*N)*np.pi/N)
 r=np.sqrt(1-z*z)
 n=np.stack([r*np.cos(phi),r*np.sin(phi),z],axis=-1)
 p=0;v=0;wall=np.cross([0,0,1],n)
 for i in range(order):
  d=1.5+i;h=d*2/D;w=1
  for j in range(order):
   if i!=j:w*=(1.5+j)/(j-i)
  x=n*(1+h)
  if interp:
   a=x*D/2-.5;l=np.floor(a);q=a-l;f=0
   for bits in itertools.product([0,1],repeat=3):
    y=(l+bits+.5)*2/D
    assert np.min(np.linalg.norm(y,axis=-1))>=1
    f+=field(y)*np.prod(np.where(bits,q,1-q),axis=-1,keepdims=True)
  else:f=field(x)
  p+=w*f[...,0:1];v+=w*(f[...,1:]-(1+h)*wall)/h
 v-=n*np.sum(v*n,axis=-1,keepdims=True)
 return [np.mean(-p[...,0]*n[...,0])*2,np.mean(v[...,0]),-np.mean(np.cross(n,v)[...,2])/2]
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow('D Nz order interpolate pressure_ratio viscous_ratio torque_ratio drag_ratio'.split())
for d,N,o,i in itertools.product([8,12,16],[24,48],[2,3],[0,1]):
 if d==8 and N==48:continue
 a,b,c=calc(d,N,o,i)
 writer.writerow([d,N,o,i,*[round(x,7) for x in (a,b,c,(a+2*b)/3)]])
