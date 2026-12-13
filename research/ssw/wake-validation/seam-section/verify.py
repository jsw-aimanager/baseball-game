"""Read stored wall profiles, or run --run to replace all eight simulations."""
from pathlib import Path
import numpy as np,sys,json,subprocess,os
jobs=Path('jobs.txt').read_text().splitlines()
q=.5*1.2*35**2
nu=1.81e-5/(1.2*35*.001)
def reverse(x,tau):
    # Interpolate crossings between facet centres, no smoothing.
    zeros=x[:-1]-tau[:-1]*np.diff(x)/np.where(np.diff(tau)==0,np.nan,np.diff(tau))
    regions=[]
    start=None
    for j in range(len(x)-1):
        if tau[j]>=0>tau[j+1]:start=zeros[j]
        if tau[j]<0<=tau[j+1]:
            regions.append((start,zeros[j]))
            start=None
    if tau[-1]<0:regions.append((start,None))
    assert all(a is None or b is None or a<b for a,b in regions)
    return regions
def vec(v):
    return str(np.round(v,6))
def measure(i,raw,meta):
    k,h,s,dt=map(float,jobs[i].split()[:4])
    assert (meta['k'],meta['h'],meta['share'],meta['dt'])==(k,h,s,dt)
    assert meta['steps']*dt==32 and meta['free']<1e-7 and meta['div']<1e-8
    assert np.all(np.isfinite(raw)) and len(raw)==49*k
    l,r,a,b,p1,c1,p2,c2,ps,cs=raw.T
    x=(l+r)/2
    dx=r-l
    assert np.allclose(l[1:],r[:-1]) and np.allclose(a[1:],b[:-1])
    assert np.all(dx>0) and max(abs(a[0]),abs(b[-1]))<1e-12 and abs(max(a)-h)<1e-8
    print('job',i,'cp pressure drag N/m, tangential N/m, Cp min/max, shear min/max Pa')
    for P,C in [(p1,c1),(p2,c2),((p1+p2)/2,(c1+c2)/2)]:
        print(vec([q*.001*P@(b-a),q*.001*C@dx,P.min(),P.max(),q*C.min(),q*C.max()]),
            'reverse mm',[(round(float(z),4) if z!=None else None,round(float(w),4) if w!=None else None) for z,w in reverse(x,C)])
    cf=(c1+c2)/2
    target=.664/np.sqrt((x+28)/nu)
    near=abs(x)<3.2
    if not h:print('flat Cf RMS relative error near seam',np.sqrt(np.mean((cf[near]/target[near]-1)**2)))
    print('peak std Cp Cf',max(ps),max(cs),'first layer y+ estimate',meta['first']/nu*np.sqrt(max(abs(cf))/2))
    return x,(p1+p2)/2,cf
def main():
    allcases=[]
    for i,args in enumerate(jobs):
        path=Path(f'wall{i}.csv')
        info=Path(f'case{i}.json')
        if '--run' in sys.argv:
            text=subprocess.check_output([sys.executable,'section.py',*args.split()],
                env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),text=True)
            lines,rows=text.split('profiles\n')
            info.write_text(lines.splitlines()[-1]+'\n')
            path.write_text('x0,x1,h0,h1,Cp16_24,Cf16_24,Cp24_32,Cf24_32,Cp_sd,Cf_sd\n'+rows)
        allcases.append(measure(i,np.loadtxt(path,delimiter=',',skiprows=1),json.loads(info.read_text())))
    for i,j in [(1,3),(1,7),(1,4),(1,5),(1,6),(1,9)]:
        x,p,c=allcases[i]
        xx,pp,cc=allcases[j]
        print(i,j,'RMS Cp Cf sampled on coarse centres',
              vec([np.sqrt(np.mean((p-np.interp(x,xx,pp))**2)),np.sqrt(np.mean((c-np.interp(x,xx,cc))**2))]))
if __name__=='__main__':main()
