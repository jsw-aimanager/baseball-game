"""Offline common-root reach accommodation, not a runtime locomotion solver."""
import numpy as np

def needed_lowering(hip, ankle_goal, reach):
    d=hip-ankle_goal
    room=np.maximum(0,reach**2-np.sum(d[:,[0,2]]**2,axis=-1))
    return np.maximum(0,d[:,1]-np.sqrt(room))

def shared_profile(requireds, dt, max_drop=.018, max_rate=.15):
    """Use the stricter leg demand; retain a bounded, symmetric rate envelope.
    Cap is fixed before looking at test results. This is an offline operation."""
    raw=np.maximum.reduce(requireds)
    cap=np.minimum(raw,max_drop)
    indices=np.arange(len(cap))
    envelope=np.max(cap[None,:]-max_rate*dt*np.abs(indices[:,None]-indices[None,:]),axis=1)
    # Averaging the envelope to avoid single-frame corners may leave residual.
    return np.convolve(np.pad(envelope,2,mode='edge'),[1/16,4/16,6/16,4/16,1/16],mode='valid'),raw
