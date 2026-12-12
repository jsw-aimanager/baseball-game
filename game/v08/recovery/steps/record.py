from pathlib import Path
base=Path(__file__).resolve().parent
__file__=str(base.parent/'footfilm.py')
s=Path(__file__).read_text().replace("for name in ['feet','nearback','front','behind']:","for name in cases:").replace("if(row.ms%50===0 || ball.owner){","if(window.film&&(row.ms%50===0 || ball.owner)){").replace("r=p.evaluate('field',cases[name]);","p.evaluate('flag=>window.film=flag',name in ['feet','nearback','lat0.45_-4','lat0.45_3']);r=p.evaluate('field',cases[name]);").replace("  subprocess.run","  if data:subprocess.run")
s=s.split("  print(name,")[0]+"""
  print(name,r['owner'],round(r['near']['gap']*1000,2),'back',round(sum(max(0,-a['along'])*2 for a in frames),3),'pick',r['pickAt'] and r['pickAt']['ms'],'during',round(sum(max(0,-a['along'])*2 for a in frames if a['hand']),3),flush=True)
 b.close()
"""
exec(s.replace("row.soles=", "row.support=humanBodies.partner.feetDown();row.soles="))
