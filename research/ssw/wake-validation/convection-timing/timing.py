"""Convection timing screen. Python 3 with PyMuPDF, Pillow and NumPy."""
import hashlib
import io
import sys
from pathlib import Path
import fitz
import numpy as np
from PIL import Image

file = Path(sys.argv[1])
assert hashlib.sha256(file.read_bytes()).hexdigest() == '8ce3d9204096e148aac58373b6fabb17194ff5a6f06e6ee5c9ad766fd9cc58b8'
with fitz.open(file) as doc:
    data = doc.extract_image(183)['image']
r,g,b = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'),dtype=int).transpose(2,0,1)


def read(tol):
    # Fig 3-32. Top separation markers at 10 deg intervals and red lift trace.
    red = (r-g>tol) & (r-b>tol) & (g<165)
    blue = (b-r>tol) & (g-r>7) & (b>95)
    red[:57] = red[349:] = False
    blue[:56] = blue[187:] = False
    xs = np.arange(104,717)
    y = np.array([np.median(np.where(red[:,x])[0]) if red[:,x].any() else np.nan for x in xs])
    ok = np.isfinite(y)
    assert ok.mean()>.9 and np.diff(xs[ok]).max()<10
    x10 = np.linspace(103,716,37)
    top = []
    for x in np.rint(x10).astype(int):
        row = np.where(blue[:,x-2:x+3])[0]
        if not len(row):
            top.append(np.nan)
            continue
        top.append((430-np.median(row))*140/414)
    lift = (223-np.interp(x10,xs[ok],y[ok]))*.6/414
    return np.array(top),lift


def bounds(u,rpm,d):
    # Selected scenarios only: 0.25 to 2 diameters, 0.25 to 1 freestream.
    time = d/u*np.array([.25,8])
    return time*1000,6*rpm*time


u = 70*.44704
print('speed_mps,rpm,D_mm,min_ms,max_ms,phase_min_deg,phase_max_deg')
for speed,rpm,d in [(u,50,.074),(u,-50,.074),(u,0,.074),(30,600,.074),
                    (30,1200,.074),(30,1800,.074),(45,240*30/np.pi,.075)]:
    t,p = bounds(speed,rpm,d)
    print(*(f'{v:.5f}' for v in (speed,rpm,d*1000,*t,*sorted(p))),sep=',')
assert np.allclose(bounds(u,-50,.074)[1],-bounds(u,50,.074)[1])
print('period_phase_deg_50rpm',[(hz,round(300/hz,3)) for hz in (73.2,98.)])
for lag in (10,30,35,40):
    sec = lag/300
    print('hypothesis_deg,ms,D_over_U_units,baseball_periods,Uc_over_U_for_2D',
          lag,*(f'{a:.4f}' for a in (sec*1000,sec*u/.074,sec*98,2*.074/(sec*u))))
print('tol,start_deg,end_deg,delta_top_deg,delta_lift_lbf')
for tol in (18,22,28):
    s,l = read(tol)
    for a,beta in [(90,130),(120,170),(170,200),(230,250),(250,280)]:
        i,j = a//10,beta//10
        assert np.isfinite(s[i]+s[j])
        print(tol,a,beta,f'{s[j]-s[i]:.3f}',f'{l[j]-l[i]:.4f}',sep=',')
    assert s[13]<s[9] and l[17]>l[12] and l[20]<l[17]
    # Only a contrast, not a wake transit estimate.
    for lo,hi in [(90,140),(230,280)]:
        ix = np.arange(lo//10,hi//10+1)
        assert np.isfinite(s[ix]).all()
        print('window,top_min_deg,lift_min_deg',lo,hi,10*ix[s[ix].argmin()],10*ix[l[ix].argmin()])

        # Conditional rounding test: each extremum within 5 degrees of grid.
        gap = 10*int(ix[l[ix].argmin()]-ix[s[ix].argmin()])
        lo_p,hi_p = bounds(u,50,.074)[1]
        print('gap_deg,rounding_only_overlap',gap,bool(max(gap-10,lo_p)<=min(gap+10,hi_p)))
print('diameter_sensitivity_mm,min_deg,max_deg')
for d in (.073,.074,.0762):
    print(d*1000,*(round(float(v),4) for v in bounds(u,50,d)[1]))
