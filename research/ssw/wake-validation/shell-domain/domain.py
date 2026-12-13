"""Full spherical shell. Radius, speed and dynamic viscosity are one."""
import numpy as np, sys, json
from dataclasses import replace
from skfem import MeshTet,MeshTet2,Basis,FacetBasis,ElementTetP1,ElementTetP2,BilinearForm,asm
from skfem.models.poisson import laplace,mass
from scipy.sparse.linalg import splu,LinearOperator,gmres
ref,L=int(sys.argv[1]),int(sys.argv[2])
outer=float(sys.argv[3])
Re=float(sys.argv[4])
spin=float(sys.argv[5])
ball=MeshTet.init_ball(ref)
idx,faces=np.unique(ball.facets[:,ball.boundary_facets()].T,return_inverse=True)
faces=faces.reshape(-1,3)
mirror=int(sys.argv[6])
assert mirror in (-1,1) and ref==2 and Re==20
v=ball.p[:,idx].copy()
v[1]*=mirror
N=len(idx)
r=2.**(np.arange(L+1)/4)
assert r[-1]==outer
pts=np.hstack([v*h for h in r])
cells=[]
for j in range(L):
    for a,b,c in np.sort(faces,axis=1)+j*N:
        cells.extend([[a,b,c,c+N],[a,b,b+N,c+N],[a,a+N,b+N,c+N]])
m=MeshTet2.from_mesh(MeshTet(pts,np.array(cells).T))
x=m.doflocs.copy()
i=m.dofs.edge_dofs[0]
x[:,i]*=np.linalg.norm(x[:,m.edges],axis=0).mean(axis=0)/np.linalg.norm(x[:,i],axis=0)
m=replace(m,doflocs=x)
u=Basis(m,ElementTetP2(),intorder=5)
p=Basis(m,ElementTetP1(),quadrature=u.quadrature)
det=u.mapping.detDF(u.X)
assert np.all(det.min(axis=1)*det.max(axis=1)>0)
linear=MeshTet(pts,np.array(cells).T)
assert np.all(det[:,0]*linear.mapping().detDF(u.X)[:,0]>0)
quality=np.min(abs(det).min(axis=1)/abs(det).max(axis=1))
A=asm(laplace,u)
M=asm(mass,p).tocsc()
B=[asm(BilinearForm(lambda a,b,w,k=k:a.grad[k]*b),u,p).tocsr() for k in range(3)]
D=u.get_dofs().all()
I=np.setdiff1d(np.arange(u.N),D)
x=u.doflocs
rho=np.linalg.norm(x,axis=0)
z=np.zeros_like(rho)
def cross(x):
    return np.array([-x[1],x[0],0*x[0]])
b=1/rho
bc=.75*x[0]*x/rho**2*(b**3-b)+spin*cross(x)*b**3
bc[0]+=1-.75*b-.25*b**3
if Re==20:
    bc[:,rho>outer-.01]=np.array([[1.],[0.],[0.]])
bc[:,I]=0
assert np.allclose(rho[D],np.where(rho[D]<2,1,outer))
G=[f[:,I].tocsr() for f in B]
pre=splu(M)
def div(a):
    return sum(f@q for f,q in zip(B,a))
def solve(K,guess=None):
    lu=splu(K[I,:][:,I].tocsc())
    def response(y):
        return lu.solve(np.column_stack([f.T@y for f in G])).T
    def schur(y):
        return sum(f@q for f,q in zip(G,response(y)))+1e-10*(M@y)
    vel=bc.copy()
    vel[:,I]=lu.solve(-(K@bc.T)[I]).T
    pressure,info=gmres(LinearOperator(M.shape,matvec=schur),-div(vel),
                        M=LinearOperator(M.shape,matvec=pre.solve),rtol=1e-10,maxiter=20,restart=300,x0=guess)
    assert info==0
    vel[:,I]+=response(pressure)
    pressure-=np.sum(M@pressure)/M.sum()
    return vel,pressure
vel,pr=solve(A)
change=0.
it=0
if Re:
    for it in range(1,61):
        conv=BilinearForm(lambda a,b,w:sum(w['wind'][k]*a.grad[k] for k in range(3))*b)
        wind=np.array([u.interpolate(q) for q in vel])
        K=A+(Re/2)*asm(conv,u,wind=wind)
        new,pr=solve(K,pr)
        change=float(np.max(abs(new-vel)))
        vel=new if Re!=20 else .65*new+.35*vel
        if change<1e-9:break
    assert change<1e-9
wall=m.boundary_facets()
wall=wall[np.max(rho[m.facets[:,wall]],axis=0)<1.01]
assert len(wall)==len(faces)
# First three vertices of each boundary tetrahedron lie on the inner sphere.
from skfem.quadrature import get_quadrature_tri
ids=np.arange(0,3*len(wall),3,dtype=np.int32)
assert np.allclose(rho[m.t[:3,ids]],1)
q,w=get_quadrature_tri(5)
q=np.vstack([q,0*w])
f=Basis(m,ElementTetP2(),elements=ids,quadrature=(q,w))
h=Basis(m,ElementTetP1(),elements=ids,quadrature=(q,w))
J=f.mapping.DF(q,tind=ids)
pos=np.asarray(f.global_coordinates())
normal=np.cross(J[:,0],J[:,1],axis=0)
area=np.linalg.norm(normal,axis=0)
n=normal/area*np.sign((normal*pos).sum(axis=0))
ds=area*w
assert np.all((pos*n).sum(axis=0)>0)
P=-n*np.asarray(h.interpolate(pr))
grad=np.array([f.interpolate(q).grad for q in vel])
V=np.einsum('ijab,jab->iab',grad+grad.swapaxes(0,1),n)
T=V-n*(V*n).sum(axis=0)
def integ(q):
    return (q*ds).sum(axis=(1,2)).tolist()
torque=integ(np.cross(pos,P+V,axis=0))
# Sign is fluid on solid. Reassemble at final velocity.
from skfem import LinearForm
wind=np.array([u.interpolate(q) for q in vel])
K=A+(Re/2)*asm(conv,u,wind=wind)
res=np.array([b.T@pr-K@q for b,q in zip(B,vel)])
inner=D[rho[D]<2]
# The divergence-free tensor grad(u)^T - div(u) I restores
# the transpose flux without changing the volume equation.
du=np.array([u.interpolate(q).grad for q in vel])
delta=du.swapaxes(0,1).copy()
for k in range(3):
    delta[k,k]-=np.trace(du,axis1=0,axis2=1)
extra=np.array([asm(LinearForm(lambda v,w,k=k:sum(delta[k,j]*v.grad[j] for j in range(3))),u) for k in range(3)])
def reaction(a):
    return [*a[:,inner].sum(axis=1),np.cross(x[:,inner],a[:,inner],axis=0)[2].sum()]
weak=reaction(res-extra)
lap=reaction(res)
pt=integ(np.cross(pos,P+T,axis=0))[2]
print(json.dumps(dict(mirror=mirror,weak=weak,lap=lap,pt=pt,free=float(np.max(abs(res[:,I]))),null_free=float(np.max(abs(extra[:,I]))),ref=ref,layers=L,outer=outer,Re=Re,spin=spin,first=r[1]-1,
    cells=int(m.nelements),unknowns=int(3*u.N+p.N),area=ds.sum(),jac_ratio=quality,
    weak_div=np.max(abs(div(vel))),iterations=it,change=change,
    pressure=integ(P),viscous=integ(V),tangent=integ(T),torque=torque)))
