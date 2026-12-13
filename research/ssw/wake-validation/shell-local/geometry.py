"""Audit curved P2 geometry without solving flow. Output CSV on stdout."""
from pathlib import Path
import sys, csv
import numpy as np
from skfem.quadrature import get_quadrature_tri
code=Path('bump.py').read_text().split('A=asm')[0]
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('level mirror h side wall_nodes moved half_height peak h_over_first radial_gap_error min_Jratio relative_increment_error absolute_radius_error smooth_radius_error cap_rms_relative core_max_relative normal_rms_deg cap_absolute_max'.split())
runs=Path('jobs.txt').read_text().splitlines()
for args in [' '.join(j.split()[:-1]+['0']) for j in runs if j.endswith(' 1')]+runs:
    sys.argv=['bump.py',*args.split()]
    ctx={}
    exec(code,ctx)
    m,u,rho,parent,rise,r,h,profile=[ctx[k] for k in ['m','u','radius','parent','rise','r','height','profile']]
    wall=np.isclose(rho,1)
    assert np.array_equal(m.doflocs[:,rho>=3],parent[:,rho>=3])
    N=ctx['N']
    rr=np.linalg.norm(m.doflocs[:,:2*N],axis=0)
    gap=np.max(abs(rr[N:]-rr[:N]-(r[1]-1)))
    assert gap<1e-12
    ids=np.flatnonzero(np.max(rho[m.t[:3]],axis=0)<1.01).astype(np.int32)
    assert len(ids)>=512
    q,weights=get_quadrature_tri(10)
    q=np.vstack([q,np.zeros(q.shape[1])])
    phi=np.array([u.elem.lbasis(q,i)[0] for i in range(10)])
    def evaluate(nodes):
        return np.einsum('ijk,jl->ikl',nodes[:,m.dofs.element_dofs[:,ids]],phi).reshape(3,-1)
    x0,x=evaluate(parent),evaluate(m.doflocs)
    r0,r1=np.linalg.norm(x0,axis=0),np.linalg.norm(x,axis=0)
    target=profile(x0/r0)
    err=np.max(abs(r1-r0-h*target))
    absolute=np.max(abs(r1-1-h*profile(x/r1)))
    # Check orientation at vertices and mid-edge nodes in addition to quadrature.
    J=u.mapping.detDF(u.elem.doflocs.T)
    assert np.all(J*ctx['det'][:,0:1]>0)
    # Radial graph normal proportional to direction minus surface gradient / radius.
    axis,cut=ctx['axis'],ctx['cut']
    J=u.mapping.DF(q,tind=ids)
    cr=np.cross(J[:,0],J[:,1],axis=0)
    w=(np.linalg.norm(cr,axis=0)*weights).ravel()
    cr=cr.reshape(3,-1)
    cr*=np.sign((cr*x).sum(axis=0))/np.linalg.norm(cr,axis=0)
    e=x/r1
    dot=axis@e
    fp=3*h*np.maximum(dot-cut,0)**2/(1-cut)**3
    na=e-(axis[:,None]-dot*e)*fp/(1+h*profile(e))
    na/=np.linalg.norm(na,axis=0)
    angle=np.degrees(np.arccos(np.clip((cr*na).sum(axis=0),-1,1)))
    cap=dot>cut
    core=dot>np.cos(np.deg2rad(25))
    def rms(v):return np.sqrt(np.average(v[cap]**2,weights=w[cap]))
    delta=abs(r1-r0-h*target)
    a=rise[wall]
    out.writerow([ctx['level'],ctx['mirror'],h,ctx['side'],len(a),int((a>0).sum()),int((a>.5*h).sum()),a.max(),h/(r[1]-1),gap,ctx['quality'],err/h if h else None,absolute,np.max(abs(r0-1)),rms(delta)/h if h else None,delta[core].max()/h if h else None,rms(angle),abs(r1-1-h*profile(e))[cap].max()])
