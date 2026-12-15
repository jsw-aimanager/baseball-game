from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:3])
s=src.read_text()
for old,new in [('for(const sample of path){const {goal,t}=sample','const samples=typeof path==="function"?path():path;\n   for(const sample of samples){const {goal,t}=sample'),('metrics={sampleCount:path.length,failures','metrics={sampleCount:samples.length,failures'),('path:reflexPath(parryAttempt.windowMs)','path:()=>reflexPath(parryAttempt.windowMs)')]:
 if s.count(old)!=1:raise ValueError(old)
 s=s.replace(old,new)
if dst.exists():raise FileExistsError(dst)
dst.write_text(s)
