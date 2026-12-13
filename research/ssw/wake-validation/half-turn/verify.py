import csv, numpy as np
def table(f):
    with open(f+'.csv') as stream:return list(csv.DictReader(stream))
def vals(r,k):return np.array([float(i[k]) for i in r])
for n in ['2','4']:
    rr=[r for r in table('turns') if r['seams']==n and r['cutoff']=='240' and r['rpm']=='1100' and r['start_ms']=='25']
    assert len(rr)==3
    a=vals(rr,'A1_N')*np.exp(1j*np.deg2rad(vals(rr,'phase1_deg')))
    phase=np.rad2deg(np.unwrap(np.angle(a)))
    print('CFD',n,'coherent A1, phase span',round(abs(a.mean()),6),round(np.ptp(phase),3))
    sectors=[r for r in table('sectors') if r['seams']==n]
    assert len(sectors)==96
    s=vals(sectors,'cos1_N')+1j*vals(sectors,'sin1_N')
    tot=abs(s.sum())
    ref=next(float(r['A1_N']) for r in table('fine') if r['case']==('ref' if n=='2' else '4S'))
    assert abs(tot-ref)<1e-7
    print('model',n,'net A1, triangle bound, upper, lower',np.round([tot,abs(s).sum(),abs((s[:24].sum()+s[72:].sum())),abs(s[24:72].sum())],6))
for f in ['coarse','fine']:
    cases=[r for r in table(f) if r['case']!='4S']
    assert len(cases)==17
    print(f,'max 2S A1',max(vals(cases,'A1_N')))
# Final held-out diagnostic. Remove all odd harmonics of the frozen difference signal.
for pole in ['blue','shaft']:
    rows=[r for r in table('../wake-frequency/looper') if r['name']==pole]
    for axis in ['Fx_N','Fy_N']:
        x=vals(rows,axis)
        assert len(x)==360
        odd=(x-np.roll(x,180))/2
        assert abs(odd.mean())<1e-12
        w=2*np.pi*20*np.arange(1,181)
        t=.43955520761013067
        c=2*np.fft.rfft(odd)[1:]/360*(1+1j*w*t-np.exp(1j*w*t))/w**2
        z=np.zeros(16384,complex)
        z[1:181]=c
        d=np.max(abs(np.fft.ifft(z).real))*len(z)*1000/.145
        print('Looper',pole,axis,'max odd displacement mm',round(d,4))
