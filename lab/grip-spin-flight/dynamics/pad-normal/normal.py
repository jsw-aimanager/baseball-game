"""Isolated synthetic normal-contact benchmark. SI, no D02 trajectory edits.
Dzidek et al PMC5332579 Tables 1/2 (30 degrees), effective geometry only.
Two free translating masses, one relative compression DOF. Reversible limit.
No adhesive forces, tangential motion, external work, restitution or release rule.
"""
import math as m,json
R=.0366
Rp=.0205
E0=31000.
beta=1.27
nu=.5
Re=1/(1/R+1/Rp)
M=P=.145
v0=.055
g0=.000769
steps=(.0001,.00005,.000025)
def C(r):return 4*m.sqrt(r)*E0/(3*(1-nu*nu))
def load(d):
    h=C(Re)*max(d,0.)**1.5
    if beta*h>=1:raise ValueError('outside secant domain')
    return h/(1-beta*h)
def storage(d):
    # integral of F(d) by convergent geometric series
    if d<=0:return 0.
    h=C(Re)*d**1.5
    assert beta*h<.9
    return d*h*sum((beta*h)**j/(2.5+1.5*j) for j in range(320))
def surface(g,r):
    d=max(0.,-g)
    a=m.sqrt(Re*d)
    zball=g+r*r/(2*R)
    if not d:w=pressure=0.
    elif r<=a:
        w=d-r*r/(2*Re)
        pressure=1.5*load(d)/(m.pi*a*a)*m.sqrt(max(0.,1-(r/a)**2))
    else:
        u=r/a
        w=d/m.pi*((2-u*u)*m.asin(1/u)+m.sqrt(u*u-1))
        pressure=0.
    zskin=-r*r/(2*Rp)-w
    return [r,zball,zskin,zball-zskin,pressure]
def force(g):
    if g>=0:return 0.,0.,0.
    # integrate p(r) over projected area via u=sqrt(1-(r/a)^2)
    a=m.sqrt(-Re*g)
    F=err=0.
    for k in range(8):
        for sign in (-1,1):
            u=(k+.5+sign/m.sqrt(12))/8
            r=a*m.sqrt(1-u*u)
            _,_,_,gap,p=surface(g,r)
            err=max(err,abs(gap))
            F+=2*m.pi*a*a*u*p/16
    return F,err,abs(F-load(-g))
def run(dt):
    z=g0;y=v=0.;b=v0;J=0.
    E=.5*P*v0**2
    events=[];active=False;trace=[]
    pe=ee=fe=ge=peak=depth=open_load=0.
    for i in range(round(.1/dt)):
        g=z-y+(v-b)*dt/2
        F,err,diff=force(g)
        if g>=0:open_load=max(open_load,F)
        if (F>0)!=active:events.append((i+.5)*dt);active=F>0
        if F>peak:peak=F;depth=-g
        J+=F*dt
        v1=v+F*dt/M;b1=b-F*dt/P
        z+=dt*(v+v1)/2;y+=dt*(b+b1)/2
        v,b=v1,b1
        U=storage(y-z)
        pe=max(pe,abs(M*v-J),abs(P*(b-v0)+J))
        ee=max(ee,abs(.5*M*v*v+.5*P*b*b+U-E))
        fe=max(fe,diff);ge=max(ge,err)
        if dt==steps[-1] and i%20==0:trace.append([(i+.5)*dt,g,F,v,b,U])
    a=m.sqrt(Re*depth)
    ok=len(events)==2 and z>y and v>b and open_load==0 and ge<1e-10 and fe<1e-10 and pe<1e-12 and ee<1e-7 and abs(v-v0)<1e-6 and abs(b)<1e-6
    return dict(dt=dt,events=events,peak=peak,depth=depth,area=m.pi*a*a,pmax=surface(-depth,0)[4],J=J,ball=v,pad=b,
        end_gap=z-y,pe=pe,ee=ee,fe=fe,ge=ge,open_load=open_load,ok=ok,trace=trace)
def bench():
    rows=[run(dt) for dt in steps]
    gaps=[g0,0,-rows[-1]['depth'],rows[-1]['end_gap']]
    profiles=[[surface(g,i*.00005) for i in range(151)] for g in gaps]
    flat=[dict(N=f,area_fit_mm2=91.9*f**.37,area_model_mm2=1e6*m.pi*Rp*(f/(C(Rp)*(1+beta*f)))**(2/3)) for f in (.5,1.,2.)]
    ok=(all(r['ok'] for r in rows) and all(gap>=-1e-10 and (p==0 or abs(gap)<1e-10) for profile in profiles for _,_,_,gap,p in profile)
        and all(force(g)[0]==0 for g in (.000406,.000769,.000796,0)) and all(abs(x['peak']-y['peak'])<.001 and abs(x['depth']-y['depth'])<2e-6 and max(abs(t-s) for t,s in zip(x['events'],y['events']))<.00015 for x,y in zip(rows,rows[1:])))
    return dict(synthetic=True,unit_ok=ok,flat=flat,rows=rows,gaps=gaps,profiles=profiles)
if __name__=='__main__':print(json.dumps(bench()))
