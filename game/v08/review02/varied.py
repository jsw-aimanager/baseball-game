"""Hold out eight additional seeds, with three keyboard schedules per seed."""
from pathlib import Path
folder=Path(__file__).resolve().parent
exec((folder/'moving.py').read_text().split('exec(code)')[0])
code=code.replace("p.fill('#session-seed','15')","p.fill('#session-seed',str(seed))")
assert "str(seed)" in code
exec(code)
cases=[(seed,speed,down,shift) for seed in [4,23,31,42,73,119,201,331] for speed,down,shift in [(60,280,0),(60,0,1090),(50,800,1520)]]
results=json.loads(args.output.read_text()) if args.output.exists() else []
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch())
 for seed,speed,down,shift in cases[len(results):]:
  r=trial(b,f'{seed}-{speed}-{down}-{shift}',speed,down,shift)
  r['seed']=seed
  results.append(r)
  tmp=args.output.with_suffix('.partial');tmp.write_text(json.dumps(results,separators=(',',':')));tmp.replace(args.output)
 b.close()
