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
