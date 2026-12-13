from pathlib import Path
import sys,numpy as np
env={}
exec((Path(__file__).parent.parent/'phase-lift/evaluate.py').read_text().split("print('cutoff,")[0],env)
def report(name,x,rpm,cut,start):
    x=np.asarray(x).reshape(-1,360)
    y=x-x.mean()
    z=y.ravel()
    f=np.fft.rfftfreq(z.size,60/rpm/360)
    p=np.abs(np.fft.rfft(z)/z.size)**2
    p[1:-1]*=2
    assert abs(p.sum()-np.mean(z*z))<1e-9
    # Physical reference band for 150 km/h, D=73.2 mm
    band=(f>=.18*(150/3.6)/.0732)&(f<=.25*(150/3.6)/.0732)
    peak=np.argmax(p)
    k=len(x)
    ave=y.mean(axis=0)
    repeat=np.mean(ave**2)/p.sum()
    bins=np.arange(1,9)*k
    cv=''
    if k>1:
        error=(y-(y.sum(axis=0)-y)/(k-1))
        cv=round(1-np.mean(error**2)/p.sum(),6)
    # Fold force at 180 deg and remove the coherent 1/rev harmonic separately.
    fold=(x+np.roll(x,180,axis=1))/2
    fft=np.fft.rfft(z);fft[k]=0
    resid=np.fft.irfft(fft,n=z.size)+x.mean()
    vals=[x.mean(),np.std(x),f[peak],p[peak]/p.sum(),p[band].sum()/p.sum(),repeat,fold.min(),100*(fold<0).mean(),resid.min(),100*(resid<0).mean()]
    print(name,rpm,cut,start,k,*np.round(vals,6),cv,*np.round(np.sqrt(2*p[bins]),6),sep=',')
print('source,rpm,cutoff,start_ms,turns,mean_N,sd_N,peak_hz,peak_share,reference_share,repeat_share,fold_min_N,fold_negative_pct,without1_min_N,without1_negative_pct,cv_skill,'+','.join('A%d_N'%i for i in range(1,9)))
for c in [240,235,245]:
    for rpm,t in [(1100,.025),(1110,.025),(1100,.030)]:
        for n,x in [(2,117),(4,784)]:
            data=env['cycles'](env['trace'](x,c),rpm,t)
            report('cfd'+str(n),data,rpm,c,int(t*1000))
import csv
with open('lab.csv') as f: rows=list(csv.DictReader(f))
for n in ['2','4']:
    for mode in ['base','full']:
        a=[float(r['Fy_N']) for r in rows if r['name']==n and r['mode']==mode]
        assert len(a)==360
        report(mode+n,a,1100,'','')
