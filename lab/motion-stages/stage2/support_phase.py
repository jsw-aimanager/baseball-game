"""Candidate contact ownership, driven only by pre-solve mocap data."""
import numpy as np
from scipy.ndimage import median_filter

def owner_from_source(guards, pts, dt, hysteresis=.012):
    """-1 = uncertain/unsupported, 0 = heel, 1 = forefoot.
    When both qualify, choose the lower point; preserve the current contact
    through the uncertainty band. It is kinematic evidence, not force data."""
    rel=median_filter(pts[0,:,1]-pts[1,:,1],size=5)
    vel=np.linalg.norm(np.gradient(pts[:,:,[0,2]],dt,axis=1),axis=-1)
    states=[];prev=-1
    for k in range(guards.shape[1]):
        l,r=guards[:,k]
        if not (l or r): j=-1
        elif not l: j=1
        elif not r: j=0
        elif rel[k]<-hysteresis:j=0
        elif rel[k]>hysteresis:j=1
        elif prev>=0:j=prev
        else:j=int(np.argmin(vel[:,k]))
        states.append(j);prev=j
    return np.asarray(states,dtype=int)

def target_offsets(owners, points, window=3):
    """An anchor is created once per run and is never reset each frame.
    Crossfade translations, not target world points (different anatomy)."""
    L=len(owners); corrected=np.zeros((L,2)); weights=np.zeros((2,L))
    anchors=[]; ds=np.zeros((L,2)); blend=np.zeros(L)
    edges=np.r_[0,np.flatnonzero(np.diff(owners))+1,L]
    for first,after in zip(edges[:-1],edges[1:]):
        m=int(owners[first])
        if m<0:continue
        centre=np.median(points[m,first:min(after,first+3)][:,[0,2]],axis=0)
        anchors.append((m,int(first),int(after),centre))
        for t in range(max(0,first-window),min(L,after+window)):
            u=np.clip(min((t-first+window+1)/(window+1),(after+window-t)/(window+1)),0,1)
            g=u*u*(3-2*u)
            weights[m,t]=max(weights[m,t],g)
            ds[t]+=(centre-points[m,t,[0,2]])*g
            blend[t]+=g
    corrected=ds/np.maximum(blend,1)[:,None]
    return corrected,weights,anchors
