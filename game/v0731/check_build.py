"""Assert that the candidate carries the same physics, controller and gameplay steps."""
from hashlib import sha256
from pathlib import Path
import re

game = Path(__file__).resolve().parents[1]
public = (game / "캐치볼-0.7.3.html").read_bytes()
candidate = (game / "캐치볼-0.7.3.1.html").read_bytes()
def scripts(html):
    return re.findall(rb"<script\b[^>]*>([\s\S]*?)</script>", html)

a, b = map(scripts, (public, candidate))
assert len(a) == len(b)
assert a[:-1] == b[:-1], "Scripts preceding the renderer module changed"
for begin, end in [
    (b"function updateRig(side,dt)", b"let aiPicking="),
    (b"function step(h)", b"function start()"),
]:
    def interval(module):
        return module[module.index(begin):module.index(end)]
    assert interval(a[-1]) == interval(b[-1]), begin
print("Identical physics, controller scripts and gameplay core.")
print("Public:   ", sha256(public).hexdigest())
print("Candidate:", sha256(candidate).hexdigest())

# The archived release remains the reference. The audit artifact may alter only
# the skin module, viewport projection cache and the unused legacy G gate/log.
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--optimized',type=Path)
args=parser.parse_args()
if args.optimized:
    c=scripts(args.optimized.read_bytes())
    old_prefix=[s for s in b[:-1] if b'window.CatchReady' not in s]
    assert len(old_prefix)==len(b)-2 and c[:-1]==old_prefix
    gate=b"if(e.code==='KeyG')log('g-not-required',{version:'0.7.2'});"
    old_view=(b'if(renderer.domElement.width!==innerWidth||renderer.domElement.height!==innerHeight)'
      b'renderer.setSize(innerWidth,innerHeight,false);camera.aspect=innerWidth/innerHeight;'
      b'camera.fov=Number(fov.value);camera.updateProjectionMatrix();poseHumans();')
    added=(game/'v0731'/'render_viewport.js').read_bytes()+b'\n'
    def normalize(s):
        return re.sub(rb"import \{makeHuman\} from '[^']+';",b'<VISUAL_MODULE>',s,count=1)
    adjusted=normalize(b[-1]).replace(gate,b'').replace(
       old_view,b'updateProjectionForViewport();poseHumans();').replace(
       b'window.V06={humanBodies,',added+b'window.V06={humanBodies,')
    assert normalize(c[-1])==adjusted, 'Unexpected change outside audited renderer and dead gate'
    print('Optimized variant differs only at the audited rendering and unused G points.')
    print('Optimized:',sha256(args.optimized.read_bytes()).hexdigest())
