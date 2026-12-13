import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
a=json.loads(Path('suite-v2.json').read_text())
b=json.loads(Path('suite-v6-legacy.json').read_text())
bones=json.loads(Path('../stage1/neutral.json').read_text())
I={n:i for i,(n,*_) in enumerate(bones['joints'])}
bind=np.array([j[2] for j in bones['joints']])
v=np.array(bones['positions']).reshape(-1,3); idx=np.array(bones['skinIndex']).reshape(-1,4); weights=np.array(bones['skinWeight']).reshape(-1,4)
def fk(c,mode):
    N=len(c['root']); Q=np.array(c[mode]); Rl=R.from_quat(Q.reshape(-1,4)).as_matrix().reshape(len(Q),N,3,3)
    W=[];X=[]
    for j,(_,p,*_) in enumerate(bones['joints']):
        W.append(Rl[j] if p<0 else W[p]@Rl[j])
        X.append(np.array(c['root' if mode=='a' else 'target_root']) if p<0 else X[p]+W[p]@(bind[j]-bind[p]))
    return np.array(X),np.array(W)
assert set(a)==set(b)
agg=0; out=[]
for name,c in b.items():
    assert [r[:5] for r in a[name]['contacts']]==[r[:5] for r in c['contacts']]
    assert a[name]['sha256']==c['sha256']
    assert all(r[5]<=20 for r in c['contacts'])
    agg+=len(c['contacts'])
    A,Wa=fk(c,'a'); B,Wb=fk(c,'b')
    maxdy=0.; miny=[100.,100.]
    for side in ('Left','Right'):
        foot,toe=[I[side+k] for k in ('Foot','ToeBase')]
        sel=(v[:,1]<.025)&(np.sum(weights*np.isin(idx,[foot,toe]),axis=1)>.98)
        assert sel.sum()>20
        vi=idx[sel]; vv=v[sel]; wt=weights[sel]
        def heights(X,W):
            verts=np.stack([np.einsum('vfij,vj->vfi',W[vi[:,k]],vv-bind[vi[:,k]])+X[vi[:,k]] for k in range(4)],axis=1)
            return np.einsum('vifk,vi->vfk',verts,wt)[:,:,1]
        y0,y1=heights(A,Wa),heights(B,Wb)
        maxdy=max(maxdy,float(np.max(np.abs(y1-y0))))
        miny[0]=min(miny[0],float(y0.min()));miny[1]=min(miny[1],float(y1.min()))
        assert np.linalg.norm(Wb[foot]-Wa[foot],axis=(-2,-1)).max()<1e-5
    rootdiff=np.array(c['root'])-np.array(c['target_root'])
    assert not rootdiff[:,[0,2]].any()
    assert min(rootdiff[:,1])>=-1e-7
    assert max(rootdiff[:,1])<=.018001
    assert np.max(np.abs(np.diff(rootdiff[:,1])))<=.002501
    assert maxdy<.001, (name,maxdy)
    out.append(dict(case=name,sole_min_base_mm=round(miny[0]*1000,4),sole_min_v6_mm=round(miny[1]*1000,4),sole_max_height_delta_mm=round(maxdy*1000,5)))
assert agg==59
print(json.dumps(out,indent=2))
