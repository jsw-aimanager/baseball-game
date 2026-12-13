import csv
from statistics import mean
def read(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))
def avg(group,k):
    return mean(float(row[k]) for row in group)
cfd=read('cfd')
assert len(cfd)==54
for n in ('2','4'):
    raw=[r for r in cfd if r['seams']==n]
    assert all((float(r['min_N'])<0)==(n=='2') for r in raw)
    base=[r for r in raw if (r['rpm'],r['cutoff'],r['start_ms'])==('1100','240','25')]
    print('CFD',n,'mean, minimum, negative %, ms/turn',avg(base,'mean_N'),min(float(r['min_N']) for r in base),avg(base,'negative_pct'),avg(base,'negative_ms'))
    grid=read('grid')+read('fine')
    group=[r for r in grid if r['mode']=='full' and r['seams']==n and r['sectors']=='96']
    assert len(group)==3
    print('96 sectors',n,'(steps,min N,negative ms)',[(r['steps'],r['min_N'],r['negative_ms']) for r in group])
    assert max(float(r['mean_N']) for r in group)-min(float(r['mean_N']) for r in group)<.01
history=read('history')
assert len(history)==480
for r in history:
    for s in ('top_','bottom_'):
        assert abs(sum(float(r[s+k]) for k in 'TLB')-1)<2e-8
        assert 0<=int(r[s+'pair'])<=108
for filename in ['looper','holdout']:
    for h,x,y in [('0.6604',85.6675,199.5744),('0.889',122.6771,237.7945)]:
        for pole in ['blue','shaft']:
            for dt in (['0.5','0.25'] if filename=='looper' else ['0.25']):
                a=[r for r in read(filename) if (r['pole'],r['h_mm'],r['step_ms'])==(pole,h,dt)]
                assert len(a)==4
                dx,dy=avg(a,'dx_mm'),avg(a,'dy_mm')
                print(filename,h,pole,dt,round(dx,3),round(dy,3),'pass',abs(dx/x-1)<=.25 and abs(dy/y-1)<=.25)
