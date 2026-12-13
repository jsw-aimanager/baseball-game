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
Lp=splu((asm(laplace,p)+1e-6*M).tocsc())
def solve(K,guess=None,rhs=0.,pc=None):
    lu=splu(K[I,:][:,I].tocsc())
    def response(y):
        return lu.solve(np.column_stack([f.T@y for f in G])).T
    def schur(y):
        return sum(f@q for f,q in zip(G,response(y)))+1e-10*(M@y)
    vel=bc.copy()
    vel[:,I]=lu.solve((rhs-K@bc.T)[I]).T
    pressure,info=gmres(LinearOperator(M.shape,matvec=schur),-div(vel),
                        M=LinearOperator(M.shape,matvec=pc or pre.solve),rtol=1e-10,maxiter=20,restart=300,x0=guess)
    assert info==0
    vel[:,I]+=response(pressure)
    pressure-=np.sum(M@pressure)/M.sum()
    return vel,pressure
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

order=int(sys.argv[14])
assert height in (0,.05) and order==2
mode=sys.argv[12]
steps=int(sys.argv[13])
assert mode=='ale' or (mode=='fixed' and height==0)
omega=.3*side
turns=int(sys.argv[15])
dt=2*np.pi/(.3*steps)
def rotation(t):
    c,s=np.cos(t),np.sin(t)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def rot(Q,y):
    return (Q@y.reshape(3,-1)).reshape(y.shape)
inner=D[rho[D]<2]
far=D[rho[D]>2]
grid=omega*cross(x) if mode=='ale' else np.zeros_like(x)
gcl=np.max(abs(sum(u.interpolate(q).grad[k] for k,q in enumerate(grid))))
assert gcl<1e-10
Mu=asm(mass,u)
conv=BilinearForm(lambda a,b,w:sum(w['wind'][k]*a.grad[k] for k in range(3))*b)
# Same physical divergence-free initial profile at both sets of P2 nodes.
# u = curl(f(r) ex cross x / 2). Smooth outer blend to unit stream.
rr=np.linalg.norm(x,axis=0)
b=np.minimum(1.,1.08/rr)
f0=1-1.5*b+.5*b**3
df=(1.5*b-1.5*b**3)/rr
z=np.clip((rr-16)/16,0,1)
w0=z*z*(3-2*z)
fp=df*(1-w0)+(1-f0)*6*z*(1-z)/16
world=-.5*fp*x[0]*x/rr
world[0]+=f0+(1-f0)*w0+.5*rr*fp
assert np.max(abs(world[:,inner]))<1e-12
assert np.max(abs(world[:,far]-np.eye(3)[:,0,None]))<1e-12
pr=np.zeros(p.N)
wallvel=omega*cross(x[:,inner])
e=direction[:,inner]
s=axis@e
t=np.maximum(0,(s-cut)/(1-cut))
nh=e-(axis[:,None]-e*s)*3*height*t**2/((1-cut)*(1+height*t**3))
nh/=np.linalg.norm(nh,axis=0)
fluxfix=0.
if mode=='fixed':
    wallvel-=nh*(nh*wallvel).sum(axis=0)
    tmp=bc.copy()
    tmp[:,inner]=nh
    bc[:,inner]=wallvel
    fluxfix=div(bc).sum()/div(tmp).sum()
    wallvel-=fluxfix*nh
bc[:,inner]=wallvel
peak=inner[np.argmax(axis@direction[:,inner])]
probe=int(np.argmin(np.linalg.norm(p.doflocs-1.5*axis[:,None],axis=0)))
assert np.allclose(p.doflocs,x[:,:p.N])
scale=5*np.pi
def loads(y,N,H,pres):
    P=-N*pres
    V=np.einsum('ijab,jab->iab',H+H.swapaxes(0,1),N)
    def total(a):
        return (a*ds).sum(axis=(1,2))/scale
    return np.array([total(P),total(V),total(np.cross(y,P+V,axis=0))])
for j in range(1,steps*turns+1):
    theta=omega*j*dt if mode=='ale' else 0.
    Q=rotation(theta)
    prev=Q.T@world
    bc[:,far]=Q.T[:,0,None]
    if order==2 and j>1:
        older=Q.T@history
        source=2*prev-.5*older
        advector=2*prev-older
        weight=1.5
    else:
        source=advector=prev
        weight=1.
    history=world
    rhs=Re/(2*dt)*(Mu@source.T)
    wind=np.array([u.interpolate(q) for q in advector-grid])
    K=A+Re*weight/(2*dt)*Mu+(Re/2)*asm(conv,u,wind=wind)
    # Approximate inverse pressure Schur complement, preconditioning only.
    Fp=(Re/2)*(weight/dt*M+asm(conv,p,wind=wind))
    def pc(y):
        return pre.solve(y+Fp@Lp.solve(y))
    oldp=pr
    vel,pr=solve(K,pr,rhs,pc)
    residual=rhs-K@vel.T+np.column_stack([b.T@pr for b in B])
    free=np.max(abs(residual[I]))
    weak=Q@residual[inner].sum(axis=0)/scale
    # The omitted transpose flux has zero integrated contribution for
    # prescribed rigid velocity: tangential derivatives are rigid and
    # integral of the surface normal over a closed surface is zero.
    world=Q@vel
    assert np.max(abs(world[:,far]-np.eye(3)[:,0,None]))<1e-12
    grad=np.array([f.interpolate(q).grad for q in vel])
    pres=np.asarray(h.interpolate(pr))
    local=loads(pos,n,grad,pres)
    H=np.einsum('ik,klab,jl->ijab',Q,grad,Q)
    F=loads(rot(Q,pos),rot(Q,n),H,pres)
    err=np.max(abs(F-local@Q.T))
    geom=max(np.max(abs(Q@x[:,inner]-x[:,inner])),np.max(abs(rot(Q,n)-n)))
    normal_speed=np.max(abs((np.array([f.interpolate(q) for q in vel-grid])*n).sum(axis=0)))
    assert err<1e-11 and free<1e-7 and np.max(abs(div(vel)))<1e-6
    if j%steps==0: assert geom<1e-12
    rigid=np.max(abs(world[:,inner]-omega*cross(Q@x[:,inner])))
    assert rigid<1e-12
    if mode=='ale':assert normal_speed<1e-12
    # Integrate directly about a test body-fixed offset, in world coordinates.
    ref=np.array([.01,.02,-.005])
    ref[1]*=mirror
    cm=Q@ref
    Xw,Nw=rot(Q,pos),rot(Q,n)
    P=-Nw*pres
    V=np.einsum('ikab,kab->iab',H+H.swapaxes(0,1),Nw)
    moment=(np.cross(Xw-cm[:,None,None],P+V,axis=0)*ds).sum(axis=(1,2))/scale
    shift=np.max(abs(moment-(F[2]-np.cross(cm,F[0]+F[1]))))
    assert shift<1e-11
    if len(sys.argv)>16:
        np.savez_compressed(sys.argv[16]+str(j)+'.npz',position=Xw,normal=Nw,
            area=ds,pressure=P,viscous=V)
    # Canonicalize signed zeros for the bitwise mesh and basis test.
    def digest(*fields):
        d=hashlib.sha256()
        for a in fields:d.update(np.ascontiguousarray(a+0.).tobytes())
        return d.hexdigest()
    if j==1:
        S=np.diag([1,mirror,1])
        print('mesh',digest(m.t,S@x,rot(S,pos),rot(S,n),ds,
              rot(S,f.basis[0][0].grad),rot(S,h.basis[0][0].grad)),len(ids),flush=True)
    rec=dict(j=j,weak=weak[1],free=free,div=np.max(abs(div(vel))),shift=shift,
             cpu=time.process_time(),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    for key,vec in zip(('P','V','T','F','C'),[*F,F[0]+F[1],moment]):
        rec.update({key+k:v for k,v in zip('xyz',vec)})
    print(json.dumps(rec),flush=True)
