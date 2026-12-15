from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
old='  return {...a,relative:v.map((u,i)=>u-a.wind[i]),gravity:p.gravity??9.80665}'
new="""  if((a.rho!=null&&!(Number.isFinite(a.rho)&&a.rho>0))||
     (a.nu!=null&&!(Number.isFinite(a.nu)&&a.nu>0))||
     (a.mu!=null&&!(Number.isFinite(a.mu)&&a.mu>0))){
   throw RangeError('공기 밀도와 점성은 유한한 양수여야 합니다.');
  }
  return {...a,relative:v.map((u,i)=>u-a.wind[i]),gravity:p.gravity??9.80665}"""
assert s.count(old)==1
with Path(sys.argv[2]).open('x') as f:f.write(s.replace(old,new))
