"""Check unchanged geometry and compute straight-corner tetrahedral aspect ratios."""
from pathlib import Path
import sys
import numpy as np
old=Path('../shell-wall/wall.py').read_text()
new=Path('layers.py').read_text()
for k in [1,10,11]:
    code=old if k==1 else new
    sys.argv=['run','2','20','32','20','0','1','1',str(k)]
    obj={}
    exec(code.split('u=Basis(')[0],obj)
    m=obj['m']
    coord=m.doflocs[:,m.dofs.element_dofs]
    ids=np.flatnonzero(np.max(np.linalg.norm(coord[:,:3],axis=0),axis=0)<1.01)
    wall=coord[:,:3,ids]
    outside=coord[:,:,-4608:]
    if k==1: b,c=wall,outside
    assert len(ids)==512 and np.max(abs(b-wall))<1e-12 and np.max(abs(c-outside))<1e-12
    obj.update(ids=ids)
    exec("linear=MeshTet(pts,np.array(cells).T)\nu=Basis(m,ElementTetP2(),intorder=5)\n"+new[new.index('verts=m.p'):new.index('print(json.dumps')],obj)
    a=obj['aspect']
    # Additional sign check at vertices and P2 edge midpoints, complementary to volume quadrature.
    uv=obj['u']
    J=uv.mapping.DF(uv.elem.doflocs.T)
    test=np.moveaxis(J,(0,1),(-2,-1))
    signed=np.linalg.det(test)*np.sign(obj['linear'].mapping().detDF(uv.X)[:,0,None])
    print('P2 samples',k,'nonpositive',np.sum(signed<=0),'condition',np.linalg.cond(test).max())
    print(k,len(a),np.max(abs(c-outside)),np.percentile(a,95),a.max(),a[ids].max(),np.diff(obj['r'])[:9])
