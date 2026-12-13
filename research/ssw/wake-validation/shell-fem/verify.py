import json,sys,csv,math
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('ref layers Rout Re_D spin dr_wall elements dofs area min_Jratio weak_div iterations update px py pz vx vy vz shear_x shear_y shear_z tx ty tz Fx Fy Fz err_pct_or_Cd Cy Cmz'.split())
seen=set()
for line in sys.stdin:
    a=json.loads(line)
    re,s=a['Re'],a['spin']
    key=a['ref'],a['layers'],a['outer'],re,s
    assert key not in seen
    seen.add(key)
    assert a['jac_ratio']>0 and a['weak_div']<1e-7 and a['change']<1e-9
    assert abs(a['area']/(4*math.pi)-1)<.001
    P,V,S,T=[a[k] for k in ('pressure','viscous','tangent','torque')]
    F=[x+y for x,y in zip(P,V)]
    assert F[0]>0 and P[0]>0 and S[0]>0
    if re:
        scale=4/(math.pi*re)
        scores=[scale*F[0],scale*F[1],scale*T[2]]
        if s:assert s*T[2]<0
    else:
        scores=[100*(F[0]/(6*math.pi)-1),None,None]
    w.writerow([*key,*[a[k] for k in ('first','cells','unknowns','area','jac_ratio','weak_div','iterations','change')],*P,*V,*S,*T,*F,*scores])
assert len(seen)==14
