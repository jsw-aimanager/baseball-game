import io,sys,numpy as np,csv
from PIL import Image
from pathlib import Path
# Read original PNGs at full resolution. Reference coordinates use width 900.
colors=[(33,120,255),(228,45,0),(239,172,0),(98,4,243)]
def sample(im,n):
 scale=im.width/900
 pix=np.asarray(im)
 if n==11:
  specs=[('11',106,878.5,210,168,[(176,.02)])]
  assert im.size==(3132,1862)
 else:
  specs=[('17b',499,885.5,153.5,99,[(44,.10),(123,.10),(133,.10)]),
         ('17c',266.5,687.5,542.5,107,[(190,.05),(190,.10),(230,.05),(230,.10)])]
  assert im.size==(3894,3278)
 for panel,x0,x1,zero,dy,series in specs:
  for color,(re,s) in zip(colors,series):
   for side in ('ret','adv'):
    for a in range(45,126):
     x=x0+(x1-x0)*(a if side=='ret' else 360-a)/360
     lo=int((zero-dy*.75)*scale)
     crop=pix[lo:int((zero+dy*1.3)*scale),round((x-.95)*scale):round((x+.95)*scale)]
     yy=np.where(np.max(np.abs(crop.astype(int)-color),axis=2)<=10)[0]
     if len(yy):
      cp=(zero-(lo+.5+np.median(yy))/scale)/dy
      yield [panel,re,s,side,a,round(float(cp),5)]
if __name__=='__main__':
 w=csv.writer(sys.stdout,lineterminator='\n')
 w.writerow(['panel','Re_k','spin','side','angle','Cp'])
 for n in [11,17]:
  w.writerows(sample(Image.open(Path('fig%d.png'%n)).convert('RGB'),n))
