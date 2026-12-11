"""V5 experiment: prevent crossfade from overruling a live contact.
This is a hypothesis, not a new gate. The upstream 59 windows stay fixed."""
import numpy as np

def bounded_offsets(owners, points, correction, anchors, limit=.010):
    result=correction.copy()
    for m,start,end,anchor in anchors:
        assert np.all(owners[start:end]==m)
        exact=anchor-points[m,start:end][:,[0,2]]
        delta=correction[start:end]-exact
        trust=np.minimum(1,limit/np.maximum(1e-12,np.linalg.norm(delta,axis=-1)))
        result[start:end]=exact+delta*trust[:,None]
    return result
