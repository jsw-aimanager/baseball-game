"""Run next to original f8.png through f11.png. Writes JSON to stdout."""
import json, numpy as np
from PIL import Image
import colorsys
def rgb_to_hsv(a):
 return np.array([colorsys.rgb_to_hsv(*r) for r in a.reshape(-1,3)]).reshape(a.shape)
im={i:np.asarray(Image.open(f'f{i}.png').convert('RGB'))/255. for i in range(8,12)}
q=.5*1.225*45**2
deg=np.arange(15,166)
t=np.radians(deg)
phi=np.arange(-60,61,5)
x=-np.cos(t)
y=np.sin(t)*np.sin(np.radians(phi[:,None]))
def get(i,cx,cy,r):
 return im[i][np.rint(cy-r*y).astype(int),np.rint(cx+r*x).astype(int)]
def sample(i,dx,dy):
 h,s,v=rgb_to_hsv(get(i,739-i,485,385)).transpose(2,0,1)
 legend=rgb_to_hsv(im[i][[110,150,190,231,270,310,351,392,432,474],16])[:,0]
 d=np.abs(h[...,None]-legend)
 d=np.minimum(d,1-d)
 p=(850-300*d.argmin(-1))/q
 valid=(s>.3)&(v>.13)&(d.min(-1)<.045)&(x*x+y*y<.985**2)
 shear=get(i+2,762+dx,663+dy,560)
 white=(np.ptp(shear,axis=-1)<.03)&(shear.min(-1)>.5)
 runs=np.lib.stride_tricks.sliding_window_view(white,5,axis=1).all(-1)
 runs[:,deg[:-4]<75]=False
 sep=np.where(runs.any(1),deg[runs.argmax(1)],np.nan)
 a=deg-sep[:,None]
 valid &= np.isfinite(a)&((a<0)|white)
 u=np.where(a<0,100*a/sep[:,None],a)
 return u[valid],p[valid],sep,valid,p,u
nodes=np.arange(-90,41,5)
def profile(data):
 u,p=[np.concatenate(z) for z in list(zip(*data))[:2]]
 groups=[p[np.abs(u-k)<2.5] for k in nodes]
 assert all(map(len,groups))
 return np.array([np.mean(g) for g in groups]),list(map(len,groups))
def slope(data):
 u,p,az=[np.concatenate(z) for z in zip(*[(z[0],z[1],y[z[3]]) for z in data])]
 out=[]
 for k in nodes:
  m=np.abs(u-k)<2.5
  out.append(np.polyfit(az[m],p[m],1).tolist())
 return np.array(out).T
results=[]
for dx,dy in [(0,0),(-5,0),(5,0),(0,-5),(0,5)]:
 data=[sample(i,dx,dy) for i in [8,9]]
 if dx==dy==0:
  pooled,count=profile(data)
  seps=[np.nan_to_num(z[2],nan=-1).tolist() for z in data]
 for i,(u,p,*_) in enumerate(data):
  template,_=profile([data[1-i]])
  mask=(u>=5)&(u<=40)
  e=p[mask]-np.interp(u[mask],nodes,template)
  baseline=p[mask]-template[nodes==0]
  results.append([dx,dy,[126,159][i],len(e),np.abs(baseline).mean(),np.abs(e).mean()])
# Matched upper/lower strips on the visible side. Positive y is upward.
def contrast(z,train,fit):
 _,_,_,valid,p,u=z
 pred=np.interp(u,nodes,train)
 mask=valid & valid[::-1] & (phi[:,None]>0)&(deg>=35)&(deg<=150)
 weight=np.sin(t)**2*np.sin(np.radians(phi[:,None]))*np.radians(1)*np.radians(5)/np.pi
 def load(a):
  return float(np.sum((a[::-1]-a)[mask]*weight[mask]))
 direction=np.interp(u,nodes,fit[1])+y*np.interp(u,nodes,fit[0])
 return [int(mask.sum()),load(p),load(pred),load(direction),float(np.sum(weight[mask])*300/q)]
data=[sample(i,0,0) for i in [8,9]]
partial=[contrast(z,profile([data[1-i]])[0],slope([data[1-i]])) for i,z in enumerate(data)]
print(json.dumps(dict(fit=slope(data).round(8).tolist(),partial=partial,nodes=nodes.tolist(),counts=count,cp=pooled.round(8).tolist(),separation=seps,
 columns=['dx_px','dy_px','test_deg','points','flat_MAE_Cp','recovery_MAE_Cp'],tests=results),indent=1))
