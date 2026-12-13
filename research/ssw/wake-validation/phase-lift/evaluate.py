import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != '83ff1545aa0f2d9976043df103d692c023324fb4f1dc9264e3c82b3f4707b95e':
    raise ValueError('Unexpected poster, check axes before digitizing')
p = np.asarray(Image.open(source).convert('RGB'), dtype=int)


def trace(x0, cutoff):
    # Both plots span 456 px / 0.2 s and 184.5 px / 3 N.
    # Ignore grid, ticks and axes. Use the same threshold in both panels.
    result = []
    for dx in range(1, 456):
        v = p[312:493, x0+dx, 0]
        y = np.flatnonzero(v < cutoff) + 312
        y = y[abs(y-402.8) > 2.5]
        if min(abs(dx-t) for t in (114, 228, 342)) <= 2:
            y = y[abs(y-402.8) > 7]
        if dx <= 7:
            y = y[(abs(y-341)>2) & (abs(y-372)>2) & (abs(y-433)>2)]
        result.append((402.8-np.median(y))/61.5 if len(y) else np.nan)
    values = np.array(result)
    index = np.flatnonzero(np.isfinite(values))
    assert np.diff(index).max() <= 17
    return np.interp(np.arange(1,456), index+1, values[index])


def cycles(signal, rpm, start):
    samples = (np.arange(360)+0.5)/360
    t = start + (np.arange(3)[:,None]+samples)*60/rpm
    assert t.max()*2280 <= 455
    return np.interp(t*2280, np.arange(1,456), signal)


print('cutoff,rpm,start_ms,turn,mean2_N,mean4_N,delta4_2_N,min2_N,max2_N,min4_N,max4_N')
for cutoff in (240, 235, 245):
    signals = [trace(x,cutoff) for x in (117,784)]
    for rpm, start in [(1100,.025),(1110,.025),(1100,.030)]:
        a,b = [cycles(v,rpm,start) for v in signals]
        for i,(u,v) in enumerate(zip(a,b),1):
            vals = [u.mean(),v.mean(),v.mean()-u.mean(),u.min(),u.max(),v.min(),v.max()]
            print(cutoff,rpm,int(start*1000),i,*[f'{x:.3f}' for x in vals],sep=',')
        assert a.min()<0 and b.min()>0
        assert np.all(b.mean(axis=1)>a.mean(axis=1))

        if (cutoff,rpm,start)==(240,1100,.025):
            def report(*args):
                print(*args, file=sys.stderr)
            report('Three-turn mean N, 2S 4S difference', *[round(float(x.mean()),3) for x in (a,b,b-a)])
            report('Relative phase (deg), 2S N, 4S N, averaged across three turns')
            for i,(u,v) in enumerate(zip(a.reshape(3,12,30).mean((0,2)),b.reshape(3,12,30).mean((0,2)))):
                report(f'{30*i:03d}-{30*i+30:03d} {u:+.3f} {v:+.3f}')
            # Independent 2S plot. Check means over its shaded turn, not individual pixels.
            with Image.open(sys.argv[2]) as chart:
                if hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest() != 'a7bd6ed3f2ba0cc4a47810cddff256fadbc4585e6af4324ec5a6b59d215ad0fa':
                    raise ValueError('Unexpected 2S plot')
                r,g,blue = np.asarray(chart.convert('RGB'),dtype=int).transpose(2,0,1)
            x = np.arange(303,432)
            mask = (blue-g>32) & (g<145) & (r<125)
            h = np.array([np.median(np.where(mask[37:171,j])[0]+37) for j in x])
            independent = (103.5-h)/44.83
            paired = np.interp((x-174)*456/487,np.arange(1,456),signals[0])
            report('Shaded turn 2S N, release and poster',f'{independent.mean():.3f} {paired.mean():.3f}')
            assert abs(independent.mean()-paired.mean()) < .04
