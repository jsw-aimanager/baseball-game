"""Compare pre-C with C after release. Keep the same seed and keyboard schedule."""
from pathlib import Path
folder=Path(__file__).resolve().parent
code=(folder/'crouch_target.py').read_text().split('with sync_playwright() as api:')[0]
assert code.count("value=60")==1
exec(code.replace("value=60}"+'"""'+")","value=v}"+'"""'+",speed)").replace('p.evaluate("""()=>','p.evaluate("""v=>').replace('step(400)','step(120+down)').replace('if mode!=\'standing\':','if down:'))
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for speed in [60,64,68,72,76,80]:
  for mode in ['pre','post']:
   for down in [0,280,560]:
    rec=trial(b,16,mode);rec.update(speed=speed,down=down)
    results.append(rec)
    args.output.write_text(json.dumps(results,separators=(',',':')))
    if down:assert all(results[-2]['release'][k]==rec['release'][k] for k in ['p','v','w','q'])
 b.close()
