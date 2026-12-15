from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:3])
s=src.read_text()
def replace(old,new):
 global s
 if s.count(old)!=1: raise ValueError('expected exactly one match: '+old[:65])
 s=s.replace(old,new)
replace('rh:0,rho:1.225,nu:1.5e-5,mu:1.225*1.5e-5,wind:p.wind','rh:0,rho:p.rho??1.225,nu:p.nu??1.5e-5,mu:p.mu??((p.rho??1.225)*(p.nu??1.5e-5)),wind:p.wind')
replace('for(let i=0;i<=3600;i++){','function recoveryAt(i){\n   if(recovery[i])return recovery[i];')
replace('recovery.push(out);','return recovery[i]=out;')
replace('return recovery[k].map((v,j)=>v+(f-k)*(recovery[k+1][j]-v));','const left=recoveryAt(k),right=recoveryAt(k+1);\n  return left.map((v,j)=>v+(f-k)*(right[j]-v));')
if dst.exists():raise FileExistsError(dst)
dst.write_text(s)
