from pathlib import Path
import sys
import numpy as np
import hashlib
code=Path('wall.py').read_text().split('u=Basis(')[0]
base=None
for t,n in [(0,0),(1,0),(0,1),(1,1)]:
    sys.argv=['wall.py','2','20','32','20','0','1',str(t),str(n)]
    ctx={}
    exec(code,ctx)
    tail=ctx['tail']
    if base is None:base=tail.copy()
    diff=np.max(np.abs(base-tail))
    assert diff<1.e-12
    assert np.array_equal(ctx['r'][-20:],2.**(np.arange(1,21)/4))
    print(t,n,tail.shape[-1],diff,ctx['digest'])