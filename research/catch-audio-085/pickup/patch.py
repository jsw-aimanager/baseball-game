from pathlib import Path
import sys
src,out=map(Path,sys.argv[1:])
s=src.read_text()
for old,new in [(' const at=e=>Math.max(sim,clock(e.timeStamp));\n',''),('pendingPick={time:at(e),hand:', 'pendingPick={hand:'),('if(pendingPick && pendingPick.time<=sim){','if(pendingPick){')]:
 assert s.count(old)==1,old
 s=s.replace(old,new)
with out.open('x') as f:f.write(s)
