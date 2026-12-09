"""Bake only CC0 Walk_Loop world markers; no ball simulation or external dependency."""
import struct,json,math,bisect,hashlib,argparse
ap=argparse.ArgumentParser();ap.add_argument("--clip",default="Walk_Loop");ap.add_argument("--upper",action="store_true");ap.add_argument("--output");args=ap.parse_args()
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'assets/walk-source.glb'
if not src.is_file():
    src=src.parents[2]/'v071/assets/walk-source.glb'
data=src.read_bytes();n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n]);binary=data[28+n:]
def read(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];assert a['componentType']==5126
 offset=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',k*4)
 return [list(struct.unpack_from('<'+'f'*k,binary,offset+j*stride)) for j in range(a['count'])]
def mul(a,b):
 x,y,z,w=a;X,Y,Z,W=b
 return [w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z]
def rot(v,q):return mul(mul(q,[*v,0]),[-q[0],-q[1],-q[2],q[3]])[:3]
def mix(a,b,t,quat=False):
 if quat and sum(x*y for x,y in zip(a,b))<0:b=[-x for x in b]
 c=[x+(y-x)*t for x,y in zip(a,b)]
 if quat:
  l=math.sqrt(sum(x*x for x in c));c=[x/l for x in c]
 return c
anim=next(x for x in g['animations'] if x['name']==args.clip);tracks=[]
for c in anim['channels']:
 s=anim['samplers'][c['sampler']];tracks.append((c['target']['node'],c['target']['path'],[x[0] for x in read(s['input'])],read(s['output'])))
duration=max(t[-1] for _,_,t,_ in tracks);frames=[];names=['pelvis','thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r']
if args.upper:
 names += ['spine_03','upperarm_r','lowerarm_r','hand_r']
for frame in range(round(duration*30)+1):
 t=min(duration,frame/30);nodes=[dict(position=x.get('translation',[0,0,0]),rotation=x.get('rotation',[0,0,0,1]),scale=x.get('scale',[1,1,1])) for x in g['nodes']]
 for node,path,ts,vs in tracks:
  i=max(0,min(len(ts)-2,bisect.bisect_right(ts,t)-1));u=max(0,min(1,(t-ts[i])/(ts[i+1]-ts[i])))
  nodes[node][{'translation':'position','rotation':'rotation','scale':'scale'}[path]]=mix(vs[i],vs[i+1],u,path=='rotation')
 world={}
 def visit(i,p=[0,0,0],q=[0,0,0,1],s=[1,1,1]):
  v=nodes[i];r=rot([a*b for a,b in zip(v['position'],s)],q);P=[a+b for a,b in zip(p,r)];Q=mul(q,v['rotation']);S=[a*b for a,b in zip(s,v['scale'])];world[g['nodes'][i]['name']]=P
  for child in g['nodes'][i].get('children',[]):visit(child,P,Q,S)
 for i in g['scenes'][0]['nodes']:visit(i)
 frames.append({x:[round(v,7) for v in world[x]] for x in names})
out={'clip':args.clip,'duration':duration,'fps':30,'source_sha256':hashlib.sha256(data).hexdigest(),'frames':frames}
path=Path(args.output) if args.output else Path(__file__).resolve().parents[1]/('assets/'+args.clip+'-markers.json')
path.write_text(json.dumps(out,separators=(',',':')))
print('duration',duration,'frames',len(frames))
for i in range(0,len(frames),4):print(i,{k:frames[i][k] for k in ['pelvis','foot_l','ball_l','calf_l']})
