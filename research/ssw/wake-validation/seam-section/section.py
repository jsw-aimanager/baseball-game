"""2-D incompressible Navier-Stokes diagnostic. Length unit 1 mm, velocity unit 35 m/s."""
import numpy as np,sys,time,json,resource
from scipy.integrate import solve_ivp
from scipy.sparse import bmat
from scipy.sparse.linalg import splu
from skfem import MeshTri,Basis,FacetBasis,ElementTriP1,ElementTriP2,asm,BilinearForm
from skfem.models.poisson import laplace,mass
start=time.process_time()
k=int(sys.argv[1])
height,share,dt=map(float,sys.argv[2:5])
assert k in (2,3,4) and 0<=share<=1 and 0<=height<=1.1
U=35.
rho=1.2
mu=1.81e-5
nu=mu/(rho*U*.001)
width=36.5*np.pi/18
def cap(x,w):
    return np.cos(np.pi*np.clip(x/w,-.5,.5))**2
def wall(x):
    return height*((1-share)*cap(x,width)+share*cap(x,.82))
def segment(a,b,n):
    return np.linspace(a,b,k*n+1)[:-1]
X=np.r_[segment(-8,-4,6),segment(-4,-.6,11),segment(-.6,.6,6),segment(.6,4,11),segment(4,9,9),segment(9,16,6),16.]
eta=np.linspace(0,1,13*k+1)
H=10.
stretch=float(sys.argv[5]) if len(sys.argv)>5 else 3.7
Y=H*np.expm1(stretch*eta)/np.expm1(stretch)
m=MeshTri.init_tensor(X,Y)
x,y=m.p
y+=wall(x)*(1-y/H)
bnd=m.boundary_facets()
a,b=m.facets[:,bnd]
floor=bnd[(abs(y[a]-wall(x[a]))<1e-9)&(abs(y[b]-wall(x[b]))<1e-9)]
assert len(floor)==len(X)-1
u=Basis(m,ElementTriP2(),intorder=5)
p=Basis(m,ElementTriP1(),quadrature=u.quadrature)
B=[asm(BilinearForm(lambda a,b,w,i=i:a.grad[i]*b),u,p) for i in range(2)]
M=asm(mass,u)
A=asm(laplace,u)
adv=BilinearForm(lambda a,b,w:(w.v[0]*a.grad[0]+w.v[1]*a.grad[1])*b)
Xn,Yn=u.doflocs
wallids=u.get_dofs(facets=floor).all()
left=np.where(Xn<-7.999999)[0]
top=np.where(Yn>9.999999)[0]
# Blasius at 20 mm from a hypothetical leading edge.
bl=solve_ivp(lambda t,y:[y[1],y[2],-.5*y[0]*y[2]],(0,12),[0,0,.332057336],
             dense_output=True,rtol=1e-10,atol=1e-12)
def inlet(y):
    return bl.sol(np.clip(y/np.sqrt(20*nu),0,12))[1]
bc=np.zeros(2*u.N+p.N)
bc[left]=inlet(Yn[left])
D=np.unique(np.r_[left,wallids,left+u.N,wallids+u.N,top+u.N])
I=np.setdiff1d(np.arange(len(bc)),D)
f=FacetBasis(m,ElementTriP2(),facets=floor,intorder=5)
g=FacetBasis(m,ElementTriP1(),facets=floor,quadrature=f.quadrature)
n=-f.normals
tangent=np.array([n[1],-n[0]])
xc=f.global_coordinates()[0].mean(axis=1)
sort=np.argsort(xc)
dx=f.dx.sum(axis=1)
def output(v,pr):
    grad=np.array([f.interpolate(q).grad for q in v])
    shear=2*nu*np.einsum('ijk,ijk->jk',tangent,
         np.einsum('ijab,jab->iab',grad+grad.swapaxes(0,1),n))
    cp=2*np.asarray(g.interpolate(pr))
    return np.array([((q*f.dx).sum(axis=1)/dx)[sort] for q in [cp,shear]])
vel=np.array([inlet(Yn-np.interp(Xn,X,wall(X))),np.zeros(u.N)])
vel[:,wallids]=0
N=round(32/dt)
acc=[]
maxfree=maxdiv=maxvel=0.
for j in range(1,N+1):
    # First-order start, then BDF2 and extrapolated advecting velocity.
    if j==1:
        wind=source=vel
        fac=1.
    else:
        wind=2*vel-last
        source=2*vel-.5*last
        fac=1.5
    K=nu*A+fac/dt*M+asm(adv,u,v=np.array([u.interpolate(q) for q in wind]))
    mat=bmat([[K,None,-B[0].T],[None,K,-B[1].T],[-B[0],-B[1],None]],format='csr')
    rhs=np.r_[(M@source.T).T.ravel()/dt,np.zeros(p.N)]
    result=bc.copy()
    lu=splu(mat[I,:][:,I].tocsc(),permc_spec='COLAMD')
    result[I]=lu.solve((rhs-mat@bc)[I])
    del lu
    res=mat@result-rhs
    maxfree=max(maxfree,np.max(abs(res[I])))
    maxdiv=max(maxdiv,np.max(abs(res[2*u.N:])))
    last=vel
    vel=result[:2*u.N].reshape(2,-1)
    maxvel=max(maxvel,np.max(abs(vel)))
    assert maxvel<5 and maxfree<1e-7 and maxdiv<1e-8 and np.isfinite(result).all()
    if j==1 or j%50==0:print(j,time.process_time()-start,maxvel,flush=True)
    if j*dt>16:acc.append(output(vel,result[2*u.N:]))
xx=np.linspace(-8,16,24001)
err=np.max(abs(np.interp(xx,X,wall(X))-wall(xx)))
print(json.dumps(dict(k=k,h=height,share=share,dt=dt,steps=N,n=m.nelements,dof=len(bc),
    first=Y[1],core=X[len(X)//3+1]-X[len(X)//3],err=err,free=maxfree,div=maxdiv,vmax=maxvel,
    cpu=time.process_time()-start,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),flush=True)
print('profiles')
for row in np.column_stack([X[:-1],X[1:],wall(X[:-1]),wall(X[1:]),np.mean(acc[:len(acc)//2],axis=0).T,
                        np.mean(acc[len(acc)//2:],axis=0).T,np.std(acc,axis=0).T]):
    print(','.join('%.10g'%v for v in row))
