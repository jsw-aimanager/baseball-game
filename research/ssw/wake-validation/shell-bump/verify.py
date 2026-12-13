"""Resolve shape and mesh reflections separately. Input solver JSONL."""
import csv,json,sys,numpy as np
old=list(csv.DictReader(open('../shell-layers/loads.csv')))
cols=list(old[0])[2:]
def smooth(k):
    a=next(a for a in old if a['case']==str(k) and a['spin']=='zero')
    return np.array([float(a[c]) for c in cols])
d={}
quality=[]
for line in sys.stdin:
    if not line.strip():continue
    a=json.loads(line)
    k,g,h,s=[a[n] for n in ('rad','mirror','height','side')]
    assert a['spin']==0 and a['outer']==32 and a['Re']==20 and a['facets']==512
    assert a['change']<1e-9 and a['weak_div']<1e-7 and a['free']<1e-6
    assert a['jac_ratio']>0 and a['peak']==h and (k,g,h,s) not in d
    p,v,t=[np.array(a[n]) for n in ('pressure','viscous','tangent')]
    z=np.r_[p,v,t,p+v,a['torque'][2],a['weak'],a['mp'],a['mv'],a['mt'],v-t,a['mv']-a['mt']]/(5*np.pi)
    assert np.isfinite(z).all() and abs(z[12]-z[17]-z[18])<1e-9
    d[k,g,h,s]=z
    quality.append([k,g,h,s,*[a[n] for n in ('cells','unknowns','first','area','jac_ratio','cond','iterations','change','weak_div','free','cpu','rss_kib')]])
assert len(d)==9
zero=max(abs(d[10,1,0,1]-smooth(10)))
assert zero<1e-7
d[11,1,0,1]=smooth(11)
sign=np.array([1,-1,1]*3+[1,-1,1,-1]*2+[-1]*3+[1,-1,1,-1])
mirror0=max(abs(d[10,1,0,1]-sign*d[10,-1,0,1]))
mirror1=max(abs(d[10,1,.05,-1]-sign*d[10,-1,.05,1]))
assert max(mirror0,mirror1)<1e-7
def write(name,header,rows):
    with open(name+'.csv','w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)
write('quality','layers grid h side cells dofs first area jac_ratio cond iterations change weak_div free cpu rss_kib',quality)
write('loads','layers grid h side '+' '.join(cols),[[*key,*z] for key,z in d.items()])
rows=[]
decisions=[]
for k,h in [(10,.005),(10,.05),(11,.05)]:
    z=d[k,1,0,1]
    p,m=[d[k,1,h,i]-z for i in (1,-1)]
    even,odd=(p+m)/2,(p-m)/2
    for label,a in [('plus',p),('minus',m),('even',even),('odd',odd)]:
        rows.append([k,h,label,*a])
    floor=max(abs(z[10]),abs(z[14]),abs(even[10]),abs(even[14]),abs(odd[10]-odd[14]))
    ok=(min(abs(odd[10]),abs(odd[14]))>floor and odd[10]*odd[14]>0
        and p[10]*m[10]<0 and p[14]*m[14]<0)
    decisions.append([k,h,z[10],z[14],even[10],odd[10],odd[14],floor,int(ok)])
write('effects','layers h kind '+' '.join(cols),rows)
write('screen','layers h zeroCy weak_zeroCy evenCy oddCy weak_oddCy floor above_floor',decisions)
write('regression','zero grid_zero grid_and_shape',[[zero,mirror0,mirror1]])
