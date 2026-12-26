"""OPENBLAS_NUM_THREADS=1 python3 -B fibre.py > raw.jsonl
3D08. Dzidek PMC5332579 fitted references frozen from 3D07. Duprez preprint 10.64898/2026.02.08.704563v1 Table 1 ANISO parallel:
k1/mu=29 fixed. Overall scale only from six Dzidek 30 degree points as 3D07.
Original table mu=.007 MPa; uniform .034 MPa Young's modulus from 07 is
only a scale convention. nu=.48 fixed. No individual fibre measurements.
Samples: half model node, N, area mm2, deformed gap mm, undeformed gap mm.
Symmetry doubles force/area. Pair residuals on half. No force if gap >1e-10mm.
Require pair, fibre residuals <1e-9 in N and N mm. No transfer on any failure.
Synthetic 3D distal palmar sector, mm N MPa. No patient mesh, no tendon, nail,
deep fibres, friction, rate or finite strain. DigiTip Tables 1/2, doi 10.3390/app11125709,
Dallard 29217092 population reference, geometry team 0baba7b1dc62e62ffde6a3b3cc469743dba4f312.
Outer ellipsoid and independently tapered rigid phalanx. Anatomical dimensions
constrain an assumed interpolation, not individual MRI. Skin subdivisions
along bone-surface rays, NOT guaranteed normal thickness. Symmetry y=0;
free truncated cuts. No surface forces outside unilateral contact.
"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
from scipy.optimize import nnls
import itertools,json
ref=[[30,0.02,0.18281579834014075,21.612082155395022],[30,0.1,0.5019263444023269,39.20265777786637],[30,0.25,0.8331352786274127,55.024146477239775],[30,0.5,1.145224858934842,71.11061145327282],[30,1,1.4607370006968567,91.9],[30,2,1.7242772203077443,118.76722513558555],[45,0.02,0.18463683166622566,17.338720012459913],[45,0.1,0.4967512197166956,30.948972505827772],[45,0.25,0.8013581608998425,43.04320865180442],[45,0.5,1.0675676129248624,55.24276869792945],[45,1,1.315360352489138,70.9],[45,2,1.5061054045707423,90.99489613720992]]
def mesh(n):
    # Polar angle toward tip; latter cap tapers from distal tuft.
    t,f=np.meshgrid(np.deg2rad(np.linspace(-36,86,2*n+1)),np.deg2rad(np.linspace(0,88,n+1)),indexing='ij')
    x=np.sin(t); y=np.cos(t)*np.sin(f); z=np.cos(t)*np.cos(f)
    S=np.stack([14*x,9*y,7.5*z],-1)
    a=np.clip(x/.68,0,1); a=a*a*(3-2*a)
    b=np.clip(-x,0,1)**2
    B=np.stack([11.25*x,(2.65+1.65*a+3.85*b)*y,(1.9+.2*a+2.1*b)*z],-1)
    th=np.linalg.norm(S-B,axis=-1)
    assert th.min()>2
    U=(S-B)/th[...,None]
    layers=[B+(S-2*U-B)*w for w in np.linspace(0,1,n//4+1)]
    layers.extend(S-h*U for h in np.linspace(2,0.5,n//4+1)[1:])
    layers.extend([S-.4*U,S])
    X=np.stack(layers,2); ids=np.arange(X.size//3).reshape(X.shape[:-1])
    ijk=np.array(list(itertools.product([0,1],repeat=3)))
    el=np.stack([ids[i:i+2*n,j:j+n,k:k+len(layers)-1] for i,j,k in ijk],-1).reshape(-1,8)
    return X.reshape(-1,3),ids,el,2*ijk-1
def setup(n,layered):
    X,ids,el,sign=mesh(n)
    # Full 2x2x2 Gauss integration, small strain trilinear hex.
    tag=el[:,0]%ids.shape[-1]
    E=np.full(len(el),.034); nu=np.full(len(el),.48)
    if layered:
        E[tag>=n//4]=.08
        E[tag==n//2]=.14; E[tag==n//2+1]=1.
        nu[tag>=n//2]=.30
    mu=E/(2*(1+nu)); lam=2*mu*nu/(1-2*nu)
    D=np.zeros((len(el),6,6)); D[:,:3,:3]=lam[:,None,None]
    for k in range(6): D[:,k,k]+=mu*(2 if k<3 else 1)
    Ke=np.zeros((len(el),24,24)); dets=[]
    for pt in sign/np.sqrt(3):
        deriv=np.stack([sign[:,j]*np.prod(1+sign[:,[(j+1)%3,(j+2)%3]]*pt[[(j+1)%3,(j+2)%3]],axis=1)/8 for j in range(3)],-1)
        jac=X[el].transpose(0,2,1)@deriv
        det=np.linalg.det(jac);dets.append(det)
        G=deriv@np.linalg.inv(jac)
        B=np.zeros((len(el),6,24))
        for j in range(3):
            k=(j+1)%3;B[:,j,j::3]=G[:,:,j]
            B[:,3+j,j::3]=G[:,:,k];B[:,3+j,k::3]=G[:,:,j]
        Ke+=(B.transpose(0,2,1)@D@B)*abs(det[:,None,None])
    assert np.min(dets)*np.max(dets)>0
    dofs=(3*el[:,:,None]+np.arange(3)).reshape(-1,24)
    rows=np.repeat(dofs,24,axis=1).ravel();cols=np.tile(dofs,(1,24)).ravel()
    K=sp.coo_matrix((Ke.ravel(),(rows,cols)),shape=(X.size,X.size)).tocsc()
    free=np.ones(X.shape,bool);free[ids[:,:,0].ravel()]=False;free[ids[:,0,:].ravel(),1]=False
    free=free.ravel()
    factor=sla.splu(K[free][:,free])
    surf=ids[:,:,-1]; M=surf.size
    # Small-strain limit of tension-only I4 fibres. Two equal material shares,
    # each with a 1 mm effective thickness, meridian and circumferential.
    # W= k1/2 <2 eps>_+^2 per volume; not full exponential HGO.
    # Edge tributary areas each family sum to the reference surface area.
    S=X[surf]; pts=S.reshape(-1,3)
    E1=S[1:,1:]-S[:-1,:-1];E2=S[:-1,1:]-S[1:,:-1]
    A0=.5*np.linalg.norm(np.cross(E1,E2),axis=-1)
    edges=[];ks=[]
    for axis in [0,1]:
        ids2=np.arange(M).reshape(surf.shape)
        ii,jj=(ids2[:-1],ids2[1:]) if not axis else (ids2[:,:-1],ids2[:,1:])
        area=np.zeros_like(ii,dtype=float)
        if axis:area[:-1]+=A0/2;area[1:]+=A0/2
        else:area[:,:-1]+=A0/2;area[:,1:]+=A0/2
        for i,j,w in zip(ii.flat,jj.flat,area.flat):
            e=pts[j]-pts[i];l=np.linalg.norm(e)
            edges.append((i,j,e/l))
            ks.append(4*29*mu[0]*w/l**2)
    # Contact columns apply -n, fibre columns draw endpoints together.
    Df=sp.lil_matrix((X.size,len(edges)))
    for k,(i,j,e) in enumerate(edges):
        for m in range(3):
            Df[3*surf.flat[i]+m,k]=e[m];Df[3*surf.flat[j]+m,k]=-e[m]
    Df=Df.tocsc()
    def compliance(U):
        A=U[free].tocsc(); h=np.empty((A.shape[1],A.shape[1]))
        for i in range(0,A.shape[1],24):
            h[:,i:i+24]=A.T@factor.solve(A[:,i:i+24].toarray())
        return h
    HH=compliance(Df)+np.diag(1/np.array(ks))
    def plate(angle):
        a=np.deg2rad(angle);normal=np.array([np.sin(a),0,np.cos(a)])
        height=S@normal
        gap=(height.max()-height).ravel()
        cand=np.where(gap<4)[0];src=surf.ravel()[cand];nc=len(src)
        C=sp.coo_matrix((np.tile(-normal,nc),((src[:,None]*3+np.arange(3)).ravel(),np.arange(nc).repeat(3))),shape=(X.size,nc)).tocsc()
        U=sp.hstack([C,Df],format='csc')
        H=np.empty((U.shape[1],U.shape[1]));H[nc:,nc:]=HH
        A=U[free].tocsc()
        for i in range(0,nc,24):
            stop=min(i+24,nc)
            H[:,i:stop]=A.T@factor.solve(A[:,i:stop].toarray())
        H[:nc,nc:]=H[nc:,:nc].T
        asym=float(np.max(abs(H-H.T)));H=(H+H.T)/2
        basis=np.zeros(len(H),bool)
        def solve(d,full=False,scale=1):
            from scipy.linalg import solve as linear,solve_triangular
            b=np.r_[d-gap[cand],np.zeros(len(edges))]
            z=np.zeros_like(b)
            for _ in range(40):
                z.fill(0)
                z[basis]=linear(H[np.ix_(basis,basis)],b[basis],assume_a='pos',check_finite=False) if basis.any() else 0
                w=H@z-b
                new=(z>0)|(~basis&(w< -1.e-13))
                if np.array_equal(basis,new):break
                basis[:]=new
            else:
                L=np.linalg.cholesky(H)
                z=nnls(L.T,solve_triangular(L,b,lower=True))[0]
                basis[:]=z>0
            P=z[:nc]
            F=2*P.sum()*scale
            if not full:return F
            load=(U@z).reshape(-1,3)
            u=np.zeros(X.size);u[free]=factor.solve(load.ravel()[free])
            eq=K@u-load.ravel()
            Y=S+u.reshape(X.shape)[surf]
            g=gap-d-((Y-S)@normal).ravel()
            forces=np.zeros(M);forces[cand]=P*scale
            on=forces.reshape(surf.shape)>1e-8
            # Projected deformed tributary area, full width by reflection.
            along=np.array([np.cos(a),0,-np.sin(a)])
            Z=np.stack([Y@along,Y[:,:,1]],-1)
            ar=np.zeros_like(height)
            corners=[Z[:-1,:-1],Z[1:,:-1],Z[1:,1:],Z[:-1,1:]]
            A=sum(p[:,:,0]*q[:,:,1]-p[:,:,1]*q[:,:,0] for p,q in zip(corners,corners[1:]+corners[:1]))/2
            for i,j in [(0,0),(1,0),(1,1),(0,1)]:ar[i:i+2*n,j:j+n]+=abs(A)/4
            area=2*ar[on].sum()
            # Edges tangent to the two surface coordinate directions;
            # inside and outside one topological contact ring. Linear strain.
            from scipy.ndimage import binary_dilation,binary_erosion
            inside=on&~binary_erosion(on,border_value=1);outside=binary_dilation(on)&~on
            strain={}
            for axis,key in enumerate(['length','circ']):
                edge=np.diff(S,axis=axis);de=np.diff(Y-S,axis=axis)
                eps=(de*edge).sum(-1)/(edge**2).sum(-1)
                for label,mask in [('in',inside),('out',outside)]:
                    flag=on if label=='in' else ~on
                    ix=lambda z:z[:-1] if axis==0 else z[:,:-1]
                    iy=lambda z:z[1:] if axis==0 else z[:,1:]
                    good=ix(flag)&iy(flag)&(ix(mask)|iy(mask))
                    strain[key+label]=[int(good.sum()),float(eps[good].mean()) if good.any() else None]
            active=np.flatnonzero(on)
            residual=float(np.max(abs(eq[free]))*scale)
            cap=bool(on[0].any() or on[-1].any() or on[:,-1].any())
            # All gaps are unsnapped. Count separated nodes above solver tolerance.
            plateF=forces[:,None]*normal
            skinF=(C@P).reshape(-1,3)[surf.ravel()]*scale
            xyz=Y.reshape(-1,3)
            proj=xyz+g[:,None]*normal
            pairF=np.linalg.norm((plateF+skinF).sum(0))
            pairT=np.linalg.norm((np.cross(xyz,skinF)+np.cross(proj,plateF)).sum(0))
            constit=float(np.max(abs(z[nc:]-np.maximum(0,-Df.T@u)*ks))*scale)
            return dict(d=d,F=F,positiveGapForce=float(forces[g>1e-10].sum()*2),
              pairForce=pairF,pairMoment_Nmm=pairT,fibreResidual_N=constit,
              rawFreeGapMin_mm=float((gap-d).min()),numSeparated=int((g>1e-10).sum()),
              maxDeformedGap_mm=float(g.max()),minForce=float(forces.min()),area=area,edge=cap,asym=asym,minGap=float(g.min()),loadedGap=max(abs(g[active]),default=0),
              comp=float(max(abs(g*forces))),residual=residual,energyCheck=float(abs(u@(K@u-load.ravel()))*scale),
              samples=[[int(i),forces[i],ar.ravel()[i],g[i],gap[i]-d] for i in active],strain=strain,
              peakDisplacement=float(np.linalg.norm(Y-S,axis=2).max()))
        return solve
    return plate,dict(n=n,layered=layered,nodeCount=len(X),elements=len(el),minDet=float(np.min(np.abs(dets))),
        shell=np.stack([X[ids[:,:,0]],X[surf]],0).round(6).tolist())

# Three meshes only. One scalar per case, log least squares over all 30 deg
# loads. Preserve stiffness ratios. No 45 degree or area calibration.
def run(n,layers):
    plate,out=setup(n,layers)
    c=plate(30)
    scale=np.exp(np.mean([np.log(f/c(d)) for a,f,d,A in ref if a==30]))
    out.update(scale=scale,rows=[])
    for angle in [30,45]:
        solve=c if angle==30 else plate(45)
        for a,f,d,A in ref:
            if angle!=a:continue
            fixed=solve(d,True,scale)
            lo=0.;hi=2.
            matched=None
            if solve(hi)*scale>=f:
                for k in range(27):
                    x=(lo+hi)/2
                    if solve(x)*scale>f:hi=x
                    else:lo=x
                matched=solve((lo+hi)/2,True,scale)
            out['rows'].append(dict(angle=a,N=f,areaFit=A,fixed=fixed,matched=matched))
    return out
# Preserve 3D05/06 gates and archives separately (other geometry/solver).
# No adoption unless every fixed-force error and matched-area error <=20%,
# no truncation, gap and loaded-gap <=1e-10 mm, complementarity <=1e-11 N mm,
# residual <1e-9 N and medium-to-fine deltas <=5% for both observables.
# Strain is exploratory only; same sign across meshes needed even for direction.
for n in [8,12,16]:
    print(json.dumps(run(n,False),separators=(',',':')),flush=True)
