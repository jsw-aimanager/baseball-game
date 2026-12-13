"""Quasi-steady coefficient sensitivity. SI except labels. Run with Python 3 + SciPy."""
import numpy as np, csv, sys
from scipy.integrate import solve_ivp
from scipy.optimize import minimize_scalar,brentq
# Coarse visual anchors from Lyu et al. Fig 3 and 5, Table 1.
# Columns S, Cd, CL(2), CL(4). Upper S endpoints held outside data.
spin=np.array([[.05,.36,.05,.15],[.10,.34,.07,.16],[.15,.33,.17,.17],
 [.2,.34,.18,.21],[.25,.35,.22,.24],[.30,.36,.235,.265],
 [.37,.39,.275,.30],[.44,.41,.30,.33]])
# Re/1000, 2-seam Cd, 4-seam Cd
speed=np.array([[82,.46,.48],[100,.42,.44],[125,.39,.39],[145,.365,.38],
 [160,.35,.365],[175,.345,.36],[200,.35,.35],[235,.35,.35]])
def interp(x,a,c):
    return np.interp(x,a[:,0],a[:,c])
def trial(kind,angle,rpm,seam,d,rho,mode,dt):
    pitch=kind=='pitch'
    u0=90*.44704 if pitch else 170/3.6
    axis=np.array([0.,0.,1.]) if pitch else np.array([0.,-1.,0.])
    a=np.radians(angle)
    y0=[0,0,1.8 if pitch else 1.,u0*np.cos(a),0,u0*np.sin(a)]
    k=rho*d/1.81e-5
    rs=rpm*np.pi*d/60
    def state(y):
        v=y[3:]
        u=np.linalg.norm(v)
        re=k*u
        s=rs/u
        c=np.cross(axis,v/u)
        return u,re,s,c
    def law(re,s):
        cd=interp(s,spin,1)
        cl=interp(s,spin,2 if seam==2 else 3)
        bias=interp(re/1000,speed,1 if seam==2 else 2)-interp(144,speed,1 if seam==2 else 2)
        return cd,cl,bias
    cd0,cl0,bias0=law(k*u0,rs/u0)
    def forces(y):
        u,re,s,c=state(y)
        cd,cl,bias=law(re,s)
        if mode in ('fixed','Re'):cd,cl=cd0,cl0
        if mode in ('Re','both'):cd+=bias-bias0
        q=.5*rho*np.pi*(d/2)**2*u*u
        return cd,cl,q*cd,q*cl*c
    def ode(t,y):
        cd,cl,drag,lift=forces(y)
        v=y[3:]
        return np.r_[v,(lift-drag*v/np.linalg.norm(v))/.145+[0.,0.,-9.80665]]
    def stop(t,y):
        return y[0]-55*.3048 if pitch else y[2]
    stop.terminal=True
    sol=solve_ivp(ode,(0,15),y0,events=stop,dense_output=True,rtol=1e-9,atol=1e-10,max_step=dt)
    assert sol.status==1
    end=sol.t[-1]
    def U(t):return np.linalg.norm(sol.sol(t)[3:])
    low=min([0.,end,minimize_scalar(U,bounds=(0,end),method='bounded').x],key=U)
    grid=np.linspace(0,end,501)
    speeds=np.linalg.norm(sol.sol(grid)[3:],axis=0)
    assert U(low)<=min(speeds)+1e-5 and max(speeds)<u0+.00001
    def event(v):
        if not U(low)<v<u0:return None
        return brentq(lambda t:U(t)-v,0,low)
    def angle_down(y):
        return -np.degrees(np.arctan2(y[5],np.hypot(y[3],y[4])))
    def snap(t):
        y=sol.sol(t)
        u,re,s,c=state(y)
        cd,cl,drag,lift=forces(y)
        assert abs(lift@y[3:])<1e-9 and drag>0
        return [t,*y[:3],u,re/1000,s,s*np.linalg.norm(c),cd,cl,drag,np.linalg.norm(lift),angle_down(y)]
    key=[kind,angle,rpm,seam,d,rho,mode]
    path=[]
    for label,t in [('start',0),('Re175',event(175000/k)),('S15',event(rs/.15)),
        ('apex',None if pitch else brentq(lambda t:sol.sol(t)[5],0,end)),('slowest',low),('end',end)]:
        if t is not None:path.append(key+[label]+snap(t))
    r0,rmin=k*u0/1000,k*U(low)/1000
    se=rs/U(low)
    overlap=max(rmin,139,k*rs/.15/1000)<=min(r0,149,k*rs/.10/1000)
    return key+[r0,rmin,rs/u0,se,int(rmin<175<r0),int(rs/u0<.15<se),int(overlap),
        int(rmin<75<r0),int(rmin<82),int(rmin<210 and r0>210),int(se>.44),*snap(end)],path
keys='kind angle_deg rpm seam D_m rho mode'
obs='t_s x_m y_m z_m U_mps Re_k S S_perp Cd Cl_input drag_N lift_N down_deg'
def write(name,header,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for row in rows:w.writerow([round(float(v),7) if isinstance(v,(float,np.floating)) else v for v in row])
allrows=[]
paths=[]
tests=[]
for kind,angles,rates in [('pitch',[-3,-1.5,0],[1200]),('fly',[25,35,45],[1200,1800,2400])]:
    for angle in angles:
        for rpm in rates:
            for seam in (2,4):
                for d,rho in [(.073,1.20),(.073,1.12),(.073,1.81e-5*144000/(34.9*.073)),(.072,1.225),(.074,1.225)]:
                    for mode in ['fixed','Re','S','both']:
                        args=(kind,angle,rpm,seam,d,rho,mode)
                        row,path=trial(*args,.04)
                        allrows.append(row)
                        if angle in (-1.5,35) and rho==1.2 and seam==2:
                            paths+=path
                            check,_=trial(*args,.02)
                            tests.append(np.abs(np.array(row[-13:])-check[-13:]))
write('runs',keys+' initial_Re_k min_Re_k initial_S max_S crosses175 crossesS15 joint_box crosses75 below82 crosses210 S_clipped '+obs,allrows)
write('events',keys+' event '+obs,paths)
err=np.max(tests,axis=0)
assert err[1]<.001 and err[-1]<.001
print('checks',len(tests),'max absolute changes',obs,err)
