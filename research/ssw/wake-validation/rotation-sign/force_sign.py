"""No refit. Evaluate the analytical, fully relaxed zero-seam limit.
Uses the model's own 3D extension only. No measured plane integrated as force.
"""
import numpy as np,json,csv,sys
from pathlib import Path
p=json.loads(Path('../surface-pressure/profile.json').read_text())
def predict(Re,a,n=96,m=720):
 az=np.arange(n)*2*np.pi/n
 d=np.cos(az)[:,None]
 w=a*d
 x=np.clip((Re*(1-w)-75000)/100000,0,1)
 b=87+33*x*x*(3-2*x)+np.degrees(np.arcsin(w/1.5))
 t=(np.arange(m)+.5)*180/m
 u=np.where(t<b,100*(t/b-1),t-b)
 B,A=[np.interp(u,[-100]+p['nodes'],[front]+v) for front,v in zip([0,1],p['fit'])]
 z=np.sin(np.radians(t))
 Cp=A+B*w*z/.2
 pressure=-2*np.pi*np.mean(Cp*d*z*z)
 return [pressure,b[0,0],b[n//2,0],b[0,0]-b[n//2,0],b.min(),b.max(),-2*np.pi*np.mean(A*d*z*z),-2*np.pi*np.mean(B*w*z**3*d/.2)]
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('Re alpha measured_sign wake adv_bubble predicted_pressure_CL ret_deg adv_deg delta_deg min_deg max_deg isotropic_CL directional_CL refined_CL sign_match'.split())
for Re,cases in [(100000,[(.34,1,'down','NA'),(.53,-1,'up','NA'),(.8,1,'down','NA')]),
                 (140000,[(.21,1,'NA','early'),(.28,None,'NA','reattachment'),(.60,None,'NA','no_bubble')])]:
 for a,sign,wake,state in cases:
  y=predict(Re,a)
  v=predict(Re,a,192,1440)[0]
  assert abs(v-y[0])<.0001 and abs(y[0]+predict(Re,-a)[0])<1e-10
  assert abs(y[0]-sum(y[-2:]))<1e-10
  out.writerow([Re,a,sign,wake,state,*[round(t,7) for t in y+[v]],int(sign==np.sign(v)) if sign else None])
assert abs(predict(100000,0)[0])<1e-10
