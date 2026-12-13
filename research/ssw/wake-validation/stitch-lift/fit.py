import numpy as np, json,sys
a=np.array(json.load(open(sys.argv[1])))
f=np.fft.rfft(a,axis=0)[:13]/len(a)
c=np.fft.irfft(f*len(a),n=len(a),axis=0)
c/=np.linalg.norm(c,axis=1)[:,None]
axis=np.cross(f[1].real,f[1].imag)
axis/=np.linalg.norm(axis)
# Choose 2S through a lobe gap, midway between equatorial crossings.
z=c@axis
ix=np.where(z*np.roll(z,1)<0)[0]
p=(ix[0]+ix[1])//2
b=c[p]-axis*z[p]
b/=np.linalg.norm(b)
print(json.dumps(dict(re=f.real.round(10).tolist(),im=f.imag.round(10).tolist(),four=axis.tolist(),two=b.tolist(),rms_mm=np.sqrt(np.mean(np.sum((a-c)**2,axis=1)))*36.6)))
