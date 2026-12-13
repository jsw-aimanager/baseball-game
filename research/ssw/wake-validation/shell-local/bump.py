"""Full spherical shell. Radius, speed and dynamic viscosity are one."""
import numpy as np, sys, json, time, resource, hashlib
start=time.perf_counter()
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
tang,rad=map(int,sys.argv[7:9])
assert outer==32 and L==20 and spin==0 and tang==1 and rad in (10,11)
width=1.20**np.arange(rad)
r=np.r_[1.,1.+3*np.cumsum(width[:-1])/width.sum(),r[8:]]
L=len(r)-1
assert np.max(np.diff(r)[1:]/np.diff(r)[:-1])<1.32
pts=np.hstack([v*h for h in r])
cells=[]
for j in range(L):
    for a,b,c in np.sort(faces,axis=1)+j*N:
        cells.extend([[a,b,c,c+N],[a,b,b+N,c+N],[a,a+N,b+N,c+N]])
if tang:
    # Red split the inner triangles. Bisect adjacent cells sharing one wall edge.
    mids={}
    def mid(a,b):
        return mids.setdefault(tuple(sorted((a,b))),pts.shape[1]+len(mids))
    refined=[]
    for a,b,c,d in cells[:3*len(faces)]:
        if c<N:
            ab,bc,ac=mid(a,b),mid(b,c),mid(a,c)
            refined.extend([[a,ab,ac,d],[ab,b,bc,d],[ac,bc,c,d],[ab,bc,ac,d]])
        elif b<N:
            ab=mid(a,b)
            refined.extend([[a,ab,c,d],[ab,b,c,d]])
        else:refined.append([a,b,c,d])
    cells=refined+cells[3*len(faces):]
    extra=np.array([v[:,a]+v[:,b] for a,b in mids]).T
    pts=np.hstack([pts,extra/np.linalg.norm(extra,axis=0)])
level=int(sys.argv[11])
assert level in (0,1,2) and rad==10
# Reference orientation is inherited from the parent tetrahedron by affine bisection.
reference=pts.copy()
for angle in [50.,25.][:level]:
    # Mark both potential bump sites, regardless of side and height.
    e=MeshTet(pts,np.array(cells).T).edges
    e=e[:,np.max(np.linalg.norm(pts[:,e],axis=0),axis=0)<1.01]
    midpts=pts[:,e].mean(axis=1)
    sel=(-midpts[0]+abs(midpts[1]))/np.sqrt(2)/np.linalg.norm(midpts,axis=0)>np.cos(np.deg2rad(angle))
    extra=midpts[:,sel]
    cuts={tuple(sorted(pair)):pts.shape[1]+j for j,pair in enumerate(e[:,sel].T)}
    pts=np.hstack((pts,extra/np.linalg.norm(extra,axis=0)))
    reference=np.hstack((reference,reference[:,e[:,sel]].mean(axis=1)))
    newcells=[]
    for a,b,c,d in cells:
        ab,bc,ca=[cuts.get(tuple(sorted(edge))) for edge in [(a,b),(b,c),(c,a)]]
        count=sum(k is not None for k in (ab,bc,ca))
        if count==3:
            newcells.extend([[a,ab,ca,d],[ab,b,bc,d],[ca,bc,c,d],[ab,bc,ca,d]])
        elif count:
            # The common cut on a shared side is the same on both cells.
            chunk=[[a,b,c,d]]
            for u0,v0,k in [(a,b,ab),(b,c,bc),(c,a,ca)]:
                if k is not None:
                    for j in range(len(chunk)):
                        tet=chunk[j]
                        if u0 in tet and v0 in tet:
                            chunk[j]=[k if i==u0 else i for i in tet]
                            chunk.append([k if i==v0 else i for i in tet])
            newcells.extend(chunk)
        else:newcells.append([a,b,c,d])
    cells=newcells
pattern=hashlib.sha256(np.array(cells,dtype=np.int64).tobytes()+pts.tobytes()).hexdigest()
m=MeshTet2.from_mesh(MeshTet(pts,np.array(cells).T))
x=m.doflocs.copy()
i=m.dofs.edge_dofs[0]
x[:,i]*=np.linalg.norm(x[:,m.edges],axis=0).mean(axis=0)/np.linalg.norm(x[:,i],axis=0)
height=float(sys.argv[9])
side=int(sys.argv[10])
assert 0<=height<=.05 and side in (-1,1)
axis=np.array([-1.,side,0.])/np.sqrt(2)
cut=np.cos(np.deg2rad(50))
def profile(direction):
    return np.maximum(0,(axis@direction-cut)/(1-cut))**3
parent=x.copy()
radius=np.linalg.norm(x,axis=0)
direction=x/radius
blend=np.clip((radius-1.25)/1.75,0,1)
rise=height*profile(direction)*(1-3*blend**2+2*blend**3)
x=x+direction*rise
assert np.array_equal(x[:,radius>=3],parent[:,radius>=3])
m=replace(m,doflocs=x)
# Verify all P2 geometry nodes on cells at and beyond 4R.
tail=x[:,m.dofs.element_dofs[:,-12*3*len(faces):]]
digest=hashlib.sha256(np.ascontiguousarray(tail).tobytes()).hexdigest()
u=Basis(m,ElementTetP2(),intorder=5)
p=Basis(m,ElementTetP1(),quadrature=u.quadrature)
det=u.mapping.detDF(u.X)
assert np.all(det.min(axis=1)*det.max(axis=1)>0)
linear=MeshTet(pts,np.array(cells).T)
refsign=MeshTet(reference,np.array(cells).T).mapping().detDF(u.X)[:,0]
assert np.all(det[:,0]*refsign>0)
assert np.all(u.mapping.detDF(u.elem.doflocs.T)*refsign[:,None]>0)
flips=int(np.sum(linear.mapping().detDF(u.X)[:,0]*refsign<0))
# P2 map -> cubic determinant. Positivity of all simplex Bernstein
# coefficients is sufficient for sign preservation throughout each cell.
import itertools,math
powers=np.array([a for a in itertools.product(range(4),repeat=4) if sum(a)==3])
lam=powers/3
basis=np.prod(lam[:,None,:]**powers[None,:,:],axis=2)
basis*=np.array([6/math.prod(math.factorial(i) for i in a) for a in powers])
coeff=(u.mapping.detDF(lam[:,1:].T)/refsign[:,None])@np.linalg.inv(basis.T)
lower=float(coeff.min())
assert lower>1e-6
quality=np.min(abs(det).min(axis=1)/abs(det).max(axis=1))
A=asm(laplace,u)
M=asm(mass,p).tocsc()
B=[asm(BilinearForm(lambda a,b,w,k=k:a.grad[k]*b),u,p).tocsr() for k in range(3)]
D=u.get_dofs().all()
I=np.setdiff1d(np.arange(u.N),D)
x=u.doflocs
rho=radius
assert np.allclose(x,parent+direction*rise)
z=np.zeros_like(rho)
def cross(x):
    return np.array([-x[1],x[0],0*x[0]])
b=1/rho
bc=.75*x[0]*x/rho**2*(b**3-b)+spin*cross(x)*b**3
bc[0]+=1-.75*b-.25*b**3
if Re==20:
    bc[:,rho>outer-.01]=np.array([[1.],[0.],[0.]])
bc[:,I]=0
bc[:,D[rho[D]<2]]=0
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
        if it%5==0:print(it,change,file=sys.stderr,flush=True)
        if change<1e-9:break
    assert change<1e-9
wall=m.boundary_facets()
wall=wall[np.max(rho[m.facets[:,wall]],axis=0)<1.01]
assert len(wall)>=512 and len(m.boundary_facets())==len(wall)+128
# First three vertices of each boundary tetrahedron lie on the inner sphere.
from skfem.quadrature import get_quadrature_tri
ids=np.flatnonzero(np.max(rho[m.t[:3]],axis=0)<1.01).astype(np.int32)
assert len(ids)==len(wall)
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
edges=m.edges[:,np.max(rho[m.edges],axis=0)<1.01]
lengths=np.linalg.norm(x[:,edges[0]]-x[:,edges[1]],axis=0)
condition=np.linalg.cond(u.mapping.DF(u.X).transpose(2,3,0,1)).max()
def moment(q):
    return integ(np.cross(pos,q,axis=0))[2]
# Chord-based shape metric: longest tetrahedron edge over minimum altitude.
verts=m.p[:,m.t]
max_edge=np.max([np.linalg.norm(verts[:,i]-verts[:,j],axis=0) for i in range(4) for j in range(i)],axis=0)
max_face=np.max([np.linalg.norm(np.cross(verts[:,(i+1)%4]-verts[:,i],verts[:,(i+2)%4]-verts[:,i],axis=0),axis=0) for i in range(4)],axis=0)
aspect=max_edge*max_face/np.abs(linear.mapping().detDF(u.X)[:,0])
# Geometry is resolved by the P2 wall nodes, not by a voxel mask.
iw=D[rho[D]<2]
mask=rise[iw]>0
peak=float(rise[iw].max())
assert abs(peak-height)<1e-12
print(json.dumps(dict(bernstein_min=lower,chord_flips=flips,level=level,pattern=pattern,height=height,side=side,peak=peak,active=int(mask.sum()),half=int(np.sum(rise[iw]>height*.5)),aspect_max=aspect.max(),aspect95=np.percentile(aspect,95),aspect_wall=aspect[ids].max(),growth=np.max(np.diff(r)[1:]/np.diff(r)[:-1]),tang=tang,rad=rad,hash=digest,facets=len(wall),edge_min=lengths.min(),edge_max=lengths.max(),
    cond=condition,mp=moment(P),mv=moment(V),mt=moment(T),
    elapsed=time.perf_counter()-start,cpu=time.process_time(),rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,mirror=mirror,weak=weak,lap=lap,pt=pt,free=float(np.max(abs(res[:,I]))),null_free=float(np.max(abs(extra[:,I]))),ref=ref,layers=L,outer=outer,Re=Re,spin=spin,first=r[1]-1,
    cells=int(m.nelements),unknowns=int(3*u.N+p.N),area=ds.sum(),jac_ratio=quality,
    weak_div=np.max(abs(div(vel))),iterations=it,change=change,
    pressure=integ(P),viscous=integ(V),tangent=integ(T),torque=torque)))
