"""Read bar tops from the 2019 MLB committee report, pages 12 and 13."""
import subprocess,sys,io
from PIL import Image
pdf=sys.stdin.buffer.read()
def read(page):
    buf=subprocess.check_output(['pdftoppm','-singlefile','-f',str(page),'-scale-to','1280','-y','250','-H','755','-png','-'],input=pdf)
    return Image.open(io.BytesIO(buf)).convert('RGB')
def top(img,x,rgb):
    def match(y):
        return sum(abs(a-b) for a,b in zip(img.getpixel((x,y)),rgb))<32
    return next(y for y in range(70 if img is a else 48,265) if all(match(j) for j in range(y,y+6)))
print('figure,group,n,quantity,bar_y_px,inches,mm')
a,b=read(12),read(13)
for group,n,x in [('2013-15AS',160,373),('2015B-17',140,457),('2018',240,540),('2019',240,626)]:
    y=top(a,x,(255,192,0))
    value=.037-(y-14)*.009/255
    print(3,group,n,'seam',y,round(value,5),round(value*25.4,4),sep=',')
for group,x in [('low_drag',390),('high_drag',563)]:
    for trait,dx,color in [('lace',0,(237,125,49)),('seam',39,(165,165,165))]:
        y=top(b,x+dx,color)
        value=.037-(y-13)*.012/228
        print(4,group,12,trait,y,round(value,5),round(value*25.4,4),sep=',')
