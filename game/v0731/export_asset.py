"""Export the CC0 MPFB2 body, bind hierarchy and four normalized weights."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("origin", type=Path, help="Directory containing the three original files")
parser.add_argument("output", type=Path)
args = parser.parse_args()
rig = json.loads((args.origin / "rig.json").read_text())["bones"]
weights = json.loads((args.origin / "weights.json").read_text())["weights"]
prefix = "mixamorig:"
names = []

def add(name):
    parent = rig[name]["parent"]
    if parent and parent not in names:
        add(parent)
    if name not in names:
        names.append(name)


for name in rig:
    add(name)

verts, faces = [], []
groups = defaultdict(set)
group = ""
for line in (args.origin / "base.obj").read_text().splitlines():
    if line.startswith("v "):
        # MPFB's OBJ is Y-up and in decimeters. The rig JSON is Blender Z-up in meters.
        x, y, z = map(float, line.split()[1:])
        verts.append((x / 10, -z / 10, y / 10))
    elif line.startswith("g "):
        group = line.split()[1]
    elif line.startswith("f "):
        face = [int(item.split("/")[0]) - 1 for item in line.split()[1:]]
        if group == "body":
            faces.extend((face[0], face[i+1], face[i]) for i in range(1, len(face)-1))
        elif group.startswith("joint-"):
            groups[group].update(face)

used = sorted(set(index for face in faces for index in face))
indices = {index: i for i, index in enumerate(used)}
floor = min(verts[i][2] for i in used)

def convert(point):
    x, y, z = point
    return [round(s, 6) for s in (x*1.095, (z-floor)*1.095, y*1.095)]


def bind_position(definition):
    # The JSON fallback positions describe a different pose. Resolve its placement
    # strategy against the original OBJ before constructing inverse bind matrices.
    if definition["strategy"] == "CUBE":
        indices = groups[definition["cube_name"]]
    else:
        indices = definition["vertex_indices"]
    return tuple(sum(verts[i][axis] for i in indices) / len(indices) for axis in range(3))


influence = defaultdict(list)
for joint, name in enumerate(names):
    for index, amount in weights[name]:
        influence[index].append((amount, joint))

# Fail early if an export mixes OBJ axes/units with the bind rig.
for side in ("Left", "Right"):
    name = prefix + side + "HandMiddle3"
    tip = bind_position(rig[name]["tail"])
    nearby = [verts[i] for i, value in weights[name] if value > .7 and i in indices]
    assert nearby and min(sum((a-b)**2 for a,b in zip(v,tip))**.5 for v in nearby) < .035, name
assert 1.55 < max(verts[i][2] for i in used) - floor < 2.05

def vector_add(a, b, factor=1):
    return tuple(x+factor*y for x,y in zip(a,b))


def unit_between(a,b):
    delta = vector_add(b,a,-1)
    length = sum(x*x for x in delta)**.5
    return tuple(x/length for x in delta), length


arms = {}
for side in ("Left", "Right"):
    a,e,w = (bind_position(rig[prefix+side+n]["head"]) for n in ("Arm","ForeArm","Hand"))
    upper,ul = unit_between(a,e)
    lower,ll = unit_between(e,w)
    arms[side]=(a,e,upper,lower,ul,ll)


def arm_adjust(name, point, bone=False, tail=False):
    for side,(a,e,upper,lower,ul,ll) in arms.items():
        suffix = name.removeprefix(prefix+side)
        if suffix == name:
            continue
        start = tuple(0 for _ in point)
        if suffix == "Arm":
            progress = int(tail) if bone else sum((x-y)*d for x,y,d in zip(point,a,upper))/ul
            return vector_add(start,upper,.038*min(1,max(0,progress)))
        if suffix == "ForeArm":
            progress = int(tail) if bone else sum((x-y)*d for x,y,d in zip(point,e,lower))/ll
            return vector_add(vector_add(start,upper,.038),lower,.030*min(1,max(0,progress)))
        if suffix.startswith("Hand"):
            return vector_add(vector_add(start,upper,.038),lower,.030)
    return tuple(0 for _ in point)


skin_index, skin_weight, positions = [], [], []
for index in used:
    selected = sorted(influence[index], reverse=True)[:4]
    assert selected and sum(a for a, _ in selected) > 0, index
    total = sum(a for a, _ in selected)
    point = verts[index]
    adjusted = point
    for amount,joint in selected:
        adjusted = vector_add(adjusted,arm_adjust(names[joint],point),amount/total)
    positions.extend(convert(adjusted))

    selected += [(0, 0)] * (4-len(selected))
    skin_index.extend(joint for _, joint in selected)
    skin_weight.extend(round(amount/total, 6) for amount, _ in selected)

joints = []
for name in names:
    joint = rig[name]
    head,tail = (bind_position(joint[key]) for key in ("head","tail"))
    joints.append([
        name.removeprefix(prefix),
        names.index(joint["parent"]) if joint["parent"] else -1,
        convert(vector_add(head,arm_adjust(name,head,True))),
        convert(vector_add(tail,arm_adjust(name,tail,True,True))),
    ])
asset = {
    "joints": joints,
    "positions": positions,
    "faces": [indices[i] for face in faces for i in face],
    "skinIndex": skin_index,
    "skinWeight": skin_weight,
}
args.output.write_text(json.dumps(asset, separators=(",", ":")), encoding="utf-8")
print(f"{len(used)} vertices, {len(faces)} triangles, {len(joints)} bones")
