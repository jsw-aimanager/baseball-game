from pathlib import Path
import sys,numpy as np
env={}
exec((Path(__file__).parent.parent/'phase-lift/evaluate.py').read_text().split("print('cutoff,")[0],env)
print("seams,cutoff,rpm,start_ms,turn,mean_N,min_N,negative_pct,A1_N,A2_N,A4_N,odd_rms_N,phase1_deg,phase4_deg")
for cut in (240,235,245):
    for rpm,t in [(1100,.025),(1100,.030),(1110,.025)]:
        for n,x in [(2,117),(4,784)]:
            data=env['cycles'](env['trace'](x,cut),rpm,t)
            for i,y in enumerate(data,1):
                theta=(np.arange(360)+.5)*np.pi/180
                a,b,c=[2*np.mean(y*np.exp(-1j*k*theta)) for k in (1,2,4)]
                odd=np.sqrt(np.mean(((y-np.roll(y,180))/2)**2))
                assert odd+1e-8>=abs(a)/np.sqrt(2)
                print(n,cut,rpm,int(t*1000),i,*np.round([y.mean(),y.min(),100*(y<0).mean(),abs(a),abs(b),abs(c),odd,-np.angle(a,deg=True),-np.angle(c,deg=True)],6),sep=',')
