import io,sys
from pathlib import Path
source=Path(sys.argv[1])
env={'sys':sys}
exec((Path(__file__).resolve().parent.parent/'phase-lift/evaluate.py').read_text().split("print('cutoff,")[0],env)
print("cutoff,rpm,start_ms,seams,turn,mean_N,min_N,max_N,negative_pct,negative_ms,below_minus_005_pct")
for cutoff in (235,240,245):
 for rate,start in [(1100,.025),(1110,.025),(1100,.030)]:
  for n,x in [(2,117),(4,784)]:
   for j,f in enumerate(env['cycles'](env['trace'](x,cutoff),rate,start)):
    print(cutoff,rate,int(start*1000),n,j+1,*[round(float(t),6) for t in [f.mean(),f.min(),f.max(),100*(f<0).mean(),60000*(f<0).mean()/rate,100*(f<-.05).mean()]],sep=',')
