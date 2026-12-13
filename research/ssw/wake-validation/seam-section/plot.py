from pathlib import Path
import numpy as np
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 760" font-family="sans-serif" font-size="15" fill="#16304a"><rect width="960" height="760" fill="white"/>']
def text(x,y,s,color='#16304a',size=15):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{s}</text>')
text(46,39,'Local section at 35 m/s   |   final 0.457 ms mean',size=23)
series=[(2,'flat (fine)','#5e7185'),(1,'seam (coarse)','#bc6a16'),(3,'seam (fine)','#006c74'),(9,'seam (near-wall)','#9a4b92')]
for j,(i,s,color) in enumerate(series):
    text(95+200*j,76,s,color,17)
def X(x):return 90+59*(x+5)
for j,(label,lo,hi,ticks) in enumerate([('Height (mm)',0,1,[0,.5,1]),('Pressure coefficient',-1.5,.5,[-1.5,-1,-.5,0,.5]),('Wall shear (Pa)',-30,60,[-30,-15,0,15,30,45,60])]):
    y0=119+201*j
    text(26,y0-12,label)
    def Y(y):return y0+155*(hi-y)/(hi-lo)
    for x in [-5,-3,0,3,5,7,9]:
        svg.append(f'<path d="M{X(x)} {y0}v155" stroke="#e0e7ef"/>')
        if j==2:text(X(x)-6,y0+177,x)
    for t in ticks:
        c='#798c99' if t==0 else '#dde5ec'
        svg.append(f'<path d="M90 {Y(t)}h826" stroke="{c}"/>')
        text(44,Y(t)+5,t)
    for i,s,color in series:
        a,b,h,k,p,c,q,d,_,_=np.loadtxt(f'wall{i}.csv',delimiter=',',skiprows=1).T
        u,v=[(a,h),((a+b)/2,(p+q)/2),((a+b)/2,735*(c+d)/2)][j]
        assert v.min()>=lo and v.max()<=hi
        pts=' '.join(f'{X(x):.2f},{Y(y):.2f}' for x,y in zip(u,v) if -5<=x<=9)
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>')
text(310,738,'Distance from seam centre (mm)   →   flow')
Path('profiles.svg').write_text('\n'.join(svg+['</svg>']))
