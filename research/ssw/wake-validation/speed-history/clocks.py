"""Figure readback and a clock comparison. Flight solver excerpt from 1b5d9ce."""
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
    t=event(210000/k)
    print(mode,'start/end U Re Cd drag down',*[np.array(snap(ti))[[4,5,8,10,12]] for ti in (0,end)])
    print('time to Re210k, mean dU/dt, D|dU/dt|/U0^2',t,(U(t)-u0)/t,d*(u0-U(t))/t/u0**2)
    # Two distinct times with the same speed. This control cannot exhibit history.
    if U(low)<24<U(end):
        ta=event(24)
        tb=brentq(lambda t:U(t)-24,low,end)
        a1,a2=map(snap,(ta,tb))
        assert np.max(np.abs(np.subtract(a1[4:12],a2[4:12])))<1e-9
        print('U=24: time Cd drag angle',*[np.array(v)[[0,8,10,12]] for v in (a1,a2)])
# Coordinates from the 3900 px long-edge raster cropped at x1500 y1240.
# (abscissa at 200k,250k, y at low and high tick, labels, rising/falling curves)
for name,x0,x1,y0,y1,lo,hi,readings in [
 ('Cd',216,488,486,164,.1,.4,[(230,148,421),(240,153,432)]),
 ('Cpb',214,486,1153,889,1.,1.5,[(230,955,1115),(240,956,1117)])]:
    for re,up,down in readings:
        x=x0+(x1-x0)*(re-200)/50
        a,b=lo+(np.array([up,down])-y0)*(hi-lo)/(y1-y0)
        error=6*(hi-lo)/(y0-y1)
        print(name,re,'x, up, down, diff, +/-6px per branch',x,a,b,a-b,error)
        assert a-b>2*error
for mode in ['fixed','Re','S','both']:
    trial('fly',35,1200,2,.073,1.20,mode,.02)
