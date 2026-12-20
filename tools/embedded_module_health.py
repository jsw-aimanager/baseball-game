"""Parse recursively embedded data-URI modules without executing their contents."""
import argparse, base64, hashlib, json, re, subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("entries", type=Path, nargs="+")
args = parser.parse_args()
seen = set()
rows = []
for path in args.entries:
    text = path.read_text(encoding="utf-8")
    queue = [text]
    count = 0
    while queue:
        source = queue.pop()
        for item in re.findall(r"data:text/javascript;base64,([A-Za-z0-9+/=]+)", source):
            raw = base64.b64decode(item, validate=True)
            digest = hashlib.sha256(raw).hexdigest()
            if digest in seen:
                continue
            seen.add(digest)
            code = raw.decode("utf-8")
            result = subprocess.run(["node", "--check", "--input-type=module"],
                                    input=code, text=True, capture_output=True)
            if result.returncode:
                raise SystemExit(json.dumps({"entry": path.name, "sha256": digest,
                                             "error": result.stderr}))
            count += 1
            queue.append(code)
    rows.append({"entry": path.name, "new_unique_modules": count})
print(json.dumps({"entries": rows, "unique_modules": len(seen),
                  "scope": "syntax only; not runtime import resolution or WebGL"}, indent=2))
