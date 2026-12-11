"""Rebuild the exact offline runtime fixtures from the pinned Stage 2 source inputs."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
RIG=PARENT.parent/'stage1'/'neutral.json'
HASH='d59acc8bde0b9ab67283f457a86f3e07a32e6c1292bc4eb91808013d98640caa'
WALK=RIG.with_name('Neutral_FW.bvh')
inputs=[RIG,WALK,*[PARENT/name for name in ('Neutral_BW.bvh','Neutral_FR.bvh','Neutral_SW.bvh','Neutral_TR1.bvh')]]
missing=[p.name for p in inputs if not p.is_file()]
if missing:
    sys.exit('Missing source fixtures: '+', '.join(missing)+'; see lab/motion-stages/README.md')
if hashlib.sha256(RIG.read_bytes()).hexdigest()!=HASH:
    sys.exit('neutral.json does not match the audited neutral rig')

def run(*args,cwd=PARENT,env=None):
    subprocess.run([sys.executable,*args],cwd=cwd,env=env,check=True)

env={**os.environ,'TARGETS':'legacy'}
run('-W','error','batch_v6.py',env=env)
shutil.copyfile(PARENT/'suite-v6.json',PARENT/'suite-v6-legacy.json')
for raw,start,end,out in [(WALK,7547,7622,'left-turn'),(WALK,5899,5954,'right-turn'),
                          (PARENT/'Neutral_TR1.bvh',6735,7100,'continuous')]:
    run('-W','error','lock_v6.py',str(raw),str(start),str(end),str(HERE/(out+'.json')),env=env)
run('build.py',cwd=HERE)
