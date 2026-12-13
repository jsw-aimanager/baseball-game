import hashlib, io, sys, json
from pathlib import Path
import fitz
import numpy as np
from PIL import Image


def read(path, digest, obj):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest
    with fitz.open(path) as pdf:
        raw = pdf.extract_image(obj)['image']
    return np.array(Image.open(io.BytesIO(raw)).convert('RGB'), dtype=int)


# Original JPEGs. The grey trace in Fig 5 retains a green channel near 127
# even under the blue overlay. Exclude axes, legend and lift symbols.
def trace(mask, left, right, y0, slope):
    x = np.arange(left, right)
    y = np.array([np.median(np.where(mask[:,i])[0]) if mask[:,i].any() else np.nan for i in x])
    good = np.isfinite(y)
    assert good.mean() > .88 and np.diff(x[good]).max() < 26
    return (y0-np.interp(x, x[good], y[good]))*slope


def static(limit):
    r,g,b = still.transpose(2,0,1)
    mask = (abs(g-127)<limit) & (r<=150) & (b>=105) & (b<=200)
    mask[:219] = False
    mask[319:] = False
    # Reject sparse grey edges around the unrelated black symbols.
    density = sum(np.roll(mask.astype(int),(dy,dx),axis=(0,1)) for dx in range(-1,2) for dy in range(-2,3))
    mask &= density >= 7
    return trace(mask,109,860,254.4,0.8/488)


def moving(limit):
    r,g,b = spin.transpose(2,0,1)
    mask = (b-r>limit) & (g-r>10) & (r<180)
    mask[:149] = False
    mask[374:] = False
    return trace(mask,123,747,258,0.23148*4.4482216153/200)


still = read(sys.argv[1],'706ee54ec495c5e174d531d20a025cb53fa5c236e1a8755dafb7b36282cecff9',34)
spin = read(sys.argv[2],'8ce3d9204096e148aac58373b6fabb17194ff5a6f06e6ee5c9ad766fd9cc58b8',244)

def metrics(label, a, window):
    # Periodic resampling; do not count a repeated endpoint.
    v = np.interp(np.arange(720)/720, np.arange(len(a))/len(a), a, period=1)
    def rms(x):
        return np.sqrt(np.mean(x*x))
    def flips(eps):
        s = np.sign(v[abs(v)>eps])
        return np.count_nonzero(s!=np.roll(s,1))
    # Equal-length moving averages over all phase origins.
    b = np.r_[v,v[:window-1]]
    means = np.convolve(b, np.ones(window)/window, mode='valid')
    assert abs(means.mean()-v.mean()) < 1e-10
    assert abs(v.mean()) <= rms(means)+1e-12 <= rms(v)+2e-12
    print(label,*(f'{x:.6f}' for x in (v.mean(),rms(v),v.min(),v.max(),max(abs(v)),rms(means))),
          window, flips(.005),flips(.010),sep=',')


print('case,mean,rms,min,max,peak_abs,window_rms,window_half_degrees,flips005,flips010')
width = round(720*16/(70*.44704)*50/60)
for tol in (10,12,14):
    a = static(tol)
    # Reject isolated JPEG dark pixels near crossing symbols.
    a = np.median([np.roll(a,j) for j in range(-2,3)],axis=0)
    assert -.11 < min(a) < -.07 and .04 < max(a) < .06
    metrics(f'Borg_static_{tol}',a,360)
for tol in (22,18,30):
    # Lateral force in lbf from left axis, converted to an estimated coefficient.
    a = moving(tol)/(.5*1.225*(70*.44704)**2*np.pi*.037**2)
    metrics(f'Morrissey_50_{tol}',a,width)
for row in json.loads(Path(sys.argv[3]).read_text()):
    metrics(f"model_{row['rpm']}_{row['sectors']}",np.array(row['x']),360 if row['rpm']==0 else width)
