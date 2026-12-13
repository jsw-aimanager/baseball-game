"""Run with python3 read.py < paper.pdf, requires Poppler pdftoppm."""
import subprocess, sys, statistics
buf = subprocess.check_output(['pdftoppm','-singlefile','-f','3','-scale-to','5120',
    '-x','1930','-y','1310','-W','1420','-H','570','-gray','-'],input=sys.stdin.buffer.read())
assert buf.startswith(b'P5\n1420 570\n255\n')
pixels = buf.split(b'\n',3)[3]
print('x,spin,y10,y50,y90,Cm10ink,Cm50ink,Cm90ink')
for x in (941,967,1001,1027):
    ys = [y for y in range(446,484) for i in range(x-8,x+9) if pixels[1420*y+i]<128]
    assert len(ys)>30
    q=statistics.quantiles(ys,n=10,method='inclusive')[::4]
    zero=429+(x-741)*3/631
    print(x,round(.1*10**((x-741)/631),8),*q,
          *[round((zero-y)*.01/198,9) for y in q],sep=',')
