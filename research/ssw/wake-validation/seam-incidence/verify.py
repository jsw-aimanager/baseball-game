import csv, math, statistics
def read(f):
    with open(f+'.csv') as data:
        return list(csv.DictReader(data))
def avg(rr,k):
    return statistics.mean(float(r[k]) for r in rr)
points=read('snapshot')
assert len(points)==768
for p in points:
    assert abs(math.hypot(*[float(p[k+'_mm']) for k in 'xyz'])-36.6)<1e-7
    assert 0<=int(p['pair'])<=108 and 0<=float(p['cross_sin'])<=1
for n in ('2','4'):
    def sel(file,mode):
        return [r for r in read(file) if r['mode']==mode and r['seams']==n and r['sectors']=='96' and r['steps']=='720'][0]
    previous=sel('../boundary-history/grid','full')
    for k in ['mean_N','min_N','max_N','negative_pct']:
        assert abs(float(previous[k])-float(sel('matrix','base')[k]))<1e-7
    ref=[r for r in read('../boundary-history/cfd') if (r['cutoff'],r['rpm'],r['start_ms'],r['seams'])==('240','1100','25',n)]
    assert len(ref)==3
    print(n,'CFD',avg(ref,'mean_N'),min(float(r['min_N']) for r in ref),avg(ref,'negative_ms'))
    for file,modes in [('matrix',['base','angle','line','full','ridge']),('split',['transitionOnly','lockOnly'])]:
        for mode in modes:
            r=sel(file,mode)
            print(n,mode,r['mean_N'],r['min_N'],r['negative_ms'])
for h,x,y in [('0.6604',85.6675,199.5744),('0.889',122.6771,237.7945)]:
    for pole in ['blue','shaft']:
        a=[r for r in read('holdout') if (r['pole'],r['h_mm'])==(pole,h)]
        assert len(a)==4
        dx,dy=avg(a,'dx_mm'),avg(a,'dy_mm')
        print(h,pole,round(dx,3),round(dy,3),'pass',abs(dx/x-1)<=.25 and abs(dy/y-1)<=.25)
