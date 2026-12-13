from pathlib import Path
import sys
import numpy as np
from hashlib import sha256
code=Path('wake.py').read_text().split('u=Basis(')[0]
def mesh(L,outer,wake):
    sys.argv=['wake.py','2',str(L),str(outer),'20','0','1',str(wake)]
    context={}
    exec(code,context)
    return context['m']
def coords(m):
    return m.doflocs[:,m.dofs.element_dofs]
def digest(a):
    return sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
base=mesh(16,16,0)
outer=mesh(20,32,0)
wake=mesh(16,16,1)
a,b,c=map(coords,[base,outer,wake])
assert np.array_equal(a,b[:,:,:base.nelements])
changed=np.any(a!=c[:,:,:base.nelements],axis=(0,1))
assert np.all(np.linalg.norm(a[:,:,changed],axis=0)>=2-1.e-10)
assert np.all(a[0,:,changed]>0)
for m in [base,outer,wake]:
    # Signed cross-sections contain all original angular vertices and any new edge nodes.
    pts=m.p[:,:m.nvertices]
    print(m.nelements,m.nvertices,'positive axis vertices',np.count_nonzero((pts[0]>0)&(np.linalg.norm(pts[1:],axis=0)<1e-8)))
print('shared cells',base.nelements,'digest',digest(a))
print('changed parent cells',changed.sum(),'new vertices',wake.nvertices-base.nvertices)
