"""Derive free-arm pitch offsets from the CC0 in-place locomotion channels."""
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

kit = Path(__file__).resolve().parent
profiles = {}
with TemporaryDirectory() as scratch:
    for name in ("Walk_Loop", "Jog_Fwd_Loop", "Sprint_Loop"):
        path = Path(scratch) / f"{name}.json"
        subprocess.run([sys.executable,str(kit/"bake_walk_markers.py"),"--clip",name,
                        "--upper","--output",str(path)],check=True,
                       stdout=subprocess.DEVNULL)
        frames=json.loads(path.read_text())["frames"]
        values=[]
        for frame in frames:
            upper,elbow=frame["upperarm_r"],frame["lowerarm_r"]
            values.append(math.atan2(elbow[2]-upper[2],upper[1]-elbow[1]))
        midpoint=sum(values[:-1])/(len(values)-1)
        profiles[name]=[round(value-midpoint,5) for value in values]
(kit.parent/"assets/arm-swing0721.json").write_text(
    json.dumps(profiles,separators=(",",":"))+"\n"
)
