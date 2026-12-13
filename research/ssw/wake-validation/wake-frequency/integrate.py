import csv,numpy as np
def read(file):
    with open(file+'.csv') as f:return list(csv.DictReader(f))
def get(file,name,mode,axis):
    return np.array([float(r[axis]) for r in read(file) if r['name']==name and r['mode']==mode])
print('case,axis,steps,order,peak_hz,mean_N,A1_N,A2_N,A4_N,A6_N,dc_mm,max_abs_ac_mm,target_mm')
for file in ['lab','fine','looper']:
    hold=file=='looper'
    for name in (['blue','shaft'] if hold else ['2','4']):
        for mode in (['full'] if hold else ['base','full']):
            for axis in (['Fx_N','Fy_N'] if hold else ['Fy_N']):
                x=get(file,name,mode,axis)
                N=len(x)
                assert N==(720 if file=='fine' else 360)
                b=np.fft.rfft(x)/N
                k=np.argmax(abs(b[1:]))+1
                rate=20 if hold else 1100/60
                out=[name+'_'+mode,axis,N,k,round(rate*k,4),round(x.mean(),7),*np.round(abs(b[[1,2,4,6]])*2,7)]
                if hold:
                    # Frozen release force difference, no drag or feedback in this integration.
                    T=.43955520761013067
                    w=2*np.pi*rate*np.arange(1,N//2+1)
                    transfer=(1+1j*w*T-np.exp(1j*w*T))/w**2
                    c=2*b[1:]*transfer
                    c[-1]*=.5
                    z=np.zeros(16384,dtype=complex)
                    z[1:len(c)+1]=c
                    ac=np.fft.ifft(z).real*len(z)
                    assert abs(ac.mean())<1e-10
                    out.extend([round(x.mean()*T*T*500/.145,4),round(np.max(abs(ac))*1000/.145,4),122.677 if axis=='Fx_N' else 237.795])
                else:out.extend(['','',''])
                print(*out,sep=',')
