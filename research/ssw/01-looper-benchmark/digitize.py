"""Read published mean markers, not open circles; ±2 px is a reading bound, not trial uncertainty."""
from pathlib import Path
from PIL import Image
import csv
im=Image.open(Path(__file__).with_name('looper-source.png')).convert('RGB')
assert im.size==(526,514)
# Adjacent 4-inch ticks: X 194.8 to 300.7 and vertical/Z 118.7 to 224.6.
scale_mm=4*25.4/105.9
def center(x,y,color):
 points=[(a,b) for a in range(x-11,x+12) for b in range(y-11,y+12) if im.getpixel((a,b))==color]
 assert len(points)>100,(x,y,color,len(points))
 return [sum(a[k] for a in points)/len(points) for k in (0,1)]
rows=[]
x0,y0=center(300,225,(0,0,0))
for name,h,x,y,c in [('하단',.889,349,135,(255,0,0)),('상단',.889,221,383,(0,0,255)),('하단',.6604,326,156,(255,128,0)),('상단',.6604,237,364,(0,255,0))]:
 try: a,b=center(x,y,c)
 except AssertionError:
  c=im.getpixel((x,y));a,b=center(x,y,c)
 rows.append(dict(loop=name,height_mm=h,pixel_x=a,pixel_y=b,plot_X_mm=(a-x0)*scale_mm,plot_Z_up_mm=(y0-b)*scale_mm))
with open('looper-plot-means.csv','w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print(rows)
