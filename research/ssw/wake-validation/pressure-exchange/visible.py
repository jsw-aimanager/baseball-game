"""Test post-separation plateau sharing on visible sectors of Figs 8-11."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
from io import BytesIO
import numpy as np
from PIL import Image
import colorsys


def rgb_to_hsv(rgb):
    return np.stack(np.vectorize(colorsys.rgb_to_hsv)(*np.moveaxis(rgb,-1,0)),axis=-1)

url = 'https://media.springernature.com/full/springer-static/image/art%3A10.1007%2Fs44245-025-00111-9/MediaObjects/44245_2025_111_Fig{}_HTML.png'
hashes = [
    'ed45d565522fa742600fa47ff8950b29e6c0d35de258f1f11192335bdbb95529',
    '6aae2f0a0e2adb7a8233fafe1a848b65321583972bfc1accefa4d8ce8839d782',
    '9dbd411cfeb1ff4c262001e72bea858140a45f203e6aafa2f7034da492cd17de',
    'fa2224fd9da328bd792dc303881cf93c8a763b4e5996e388298b37ab2f5f58f5']
images = {}
for i,digest in enumerate(hashes,8):
    path = Path(f'f{i}.png')
    data = path.read_bytes() if path.exists() else urlopen(url.format(i), timeout=45).read()
    assert sha256(data).hexdigest() == digest
    images[i] = np.asarray(Image.open(BytesIO(data)).convert('RGB'))/255.


def test(i,dx,dy):
    # Provisional orthographic sphere, downstream to the right.
    phi = np.deg2rad(np.arange(-60,61,5))[:,None]
    theta = np.arange(75,156)
    x = -np.cos(np.deg2rad(theta)) + phi*0
    y = np.sin(np.deg2rad(theta))*np.sin(phi)
    def at(index,cx,cy,r):
        return images[index][np.rint(cy-r*y).astype(int),np.rint(cx+r*x).astype(int)]
    shear = at(i+2,762+dx,663+dy,560)
    white = (np.ptp(shear,axis=2)<.03)&(shear.min(axis=2)>.50)
    hsv = rgb_to_hsv(at(i,739-i,485,385))
    legend = rgb_to_hsv(images[i][[110,150,190,231,270,310,351,392,432,474],16])[:,0]
    band = abs(hsv[:,:,0,None]-legend).argmin(axis=2)
    valid = white & (hsv[:,:,1]>.37) & (x*x+y*y<.93**2)
    initial = {}
    for j,w in enumerate(white):
        idx = np.where(np.convolve(w.astype(int),np.ones(5),'valid')==5)[0]
        if not len(idx):
            continue
        k = idx[0]
        samples = band[j,k:k+5][valid[j,k:k+5]]
        if len(samples)>=3:
            initial[j] = k,np.median(samples)
    errors = []
    for j,(k,p) in initial.items():
        for t in range(k+9,min(k+21,len(theta))):
            if not valid[j,t]:
                continue
            # Exchange only where both sectors have separated.
            mix = p
            for a in (j-3,j+3):
                if a in initial and initial[a][0]<=t and white[a,t]:
                    mix += .25*(initial[a][1]-p)
            errors.append([abs(p-band[j,t]),abs(mix-band[j,t]),abs(mix-p)>0])
    e = np.array(errors)
    assert len(e)>10
    print((126,159)[i-8],dx,dy,len(initial),len(e),int(sum(e[:,2])),
          *[f'{v:.5f}' for v in e.mean(axis=0)[:2]],sep=',')


print('phase_deg,dx_px,dy_px,usable_rays,targets,changed,local_mae_bands,mixed_mae_bands')
for i in (8,9):
    for offsets in [(0,0),(-5,-5),(-5,5),(5,-5),(5,5)]:
        test(i,*offsets)
