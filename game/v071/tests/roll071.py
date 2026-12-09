"""Deterministic 8ms pose measurement, no replacement ball solver."""
from pathlib import Path
import json,re,math,base64
from playwright.sync_api import sync_playwright
from browser_setup import browser_launch
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'game/v071/evidence';OUT.mkdir(exist_ok=True);current=(ROOT/'game/캐치볼-0.7.1.html').read_text();baseline=Path(__file__).parent/'baseline/rig-motion-pass.js'
# A baseline path is optional for distribution; current measurements always run.
inputs={'current':re.search(r"import \{makeRig\} from '([^']+)'",current)[1]}
three=re.findall(r"import \* as T from '([^']+)'",current)[-1]
if baseline.exists():inputs['baseline']='data:text/javascript;base64,'+base64.b64encode(baseline.read_text().replace('../v05-release/vendor/three.module.js',three).encode()).decode()
with sync_playwright() as p:
 b=p.chromium.launch(**browser_launch());pg=b.new_page();rows=pg.evaluate("""async ({inputs,three})=>{const T=await import(three),rows=[];for(const [version,src]of Object.entries(inputs)){const {makeRig}=await import(src);for(const spec of [{strength:.4,low:0,noStep:false},{strength:.8,low:0,noStep:false},{strength:1,low:0,noStep:false},{strength:.4,low:1,noStep:true}]){const strength=spec.strength,r=makeRig(0xa95138),duration=Math.min(1.1,Math.max(.56,1.3-100*strength/3.6*.024))*(spec.low?.68:1),frames=[];for(let t=0;t<=duration;t+=.008){const phase=t/duration;r.pose(t,{...spec,throwing:phase});frames.push({t,phase,grip:r.grip.getWorldPosition(new T.Vector3()).toArray(),world:Object.fromEntries(['Rupper_arm','Rforearm','Rhand'].map(n=>[n,r.bones[n].getWorldQuaternion(new T.Quaternion()).toArray()]))})}r.root.scale.setScalar(.96);r.pose(duration*.52,{...spec,throwing:.52});const before=r.grip.getWorldPosition(new T.Vector3());r.holdBall(true,1);r.mesh.updateMatrixWorld(true);r.mesh.skeleton.update();const center=r.grip.getWorldPosition(new T.Vector3()),g=r.mesh.geometry,skin=g.attributes.skinIndex,handMetric={vertices:0,inside:0,maxDepth:0,sumDepth:0,socketShift:before.distanceTo(center)};for(let i=0;i<g.attributes.position.count;i++){if(!/^R(hand|finger)/.test(r.mesh.skeleton.bones[skin.getX(i)].name))continue;let v=new T.Vector3().fromBufferAttribute(g.attributes.position,i);if(g.morphAttributes.position?.[0])v.lerp(new T.Vector3().fromBufferAttribute(g.morphAttributes.position[0],i),r.mesh.morphTargetInfluences[0]||0);r.mesh.applyBoneTransform(i,v);v.applyMatrix4(r.mesh.matrixWorld);const depth=Math.max(0,.0366-v.distanceTo(center));handMetric.vertices++;if(depth>0){handMetric.inside++;handMetric.maxDepth=Math.max(handMetric.maxDepth,depth);handMetric.sumDepth+=depth}}rows.push({version,strength,low:spec.low,frames,handMetric})}}return rows}""",{'inputs':inputs,'three':three});b.close()
angle=lambda a,b:math.degrees(2*math.acos(min(1,abs(sum(x*y for x,y in zip(a,b))))))
summary=[]
for r in rows:
 metrics={}
 for n in ['Rupper_arm','Rforearm','Rhand']:
  pairs=[(angle(a['world'][n],b['world'][n]),a,b) for a,b in zip(r['frames'],r['frames'][1:]) if a['phase']>=.54]
  x,a,b=max(pairs,key=lambda x:x[0]);metrics[n]={'max_deg_8ms':x,'phase_from':a['phase'],'phase_to':b['phase']}
 summary.append({k:v for k,v in r.items() if k!='frames'}|{'metrics':metrics})
(OUT/'roll071.json').write_text(json.dumps({'summary':summary,'raw':rows},indent=2));print(json.dumps(summary,indent=2))
if 'baseline' in inputs:
 for a in [r for r in rows if r['version']=='current']:
  old=next(r for r in rows if r['version']=='baseline' and r['strength']==a['strength'] and r.get('low',0)==a.get('low',0));assert max(math.dist(x['grip'],y['grip']) for x,y in zip(a['frames'],old['frames']) if x['phase']<=.54)<1e-10
