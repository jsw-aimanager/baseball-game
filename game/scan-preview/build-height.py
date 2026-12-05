from pathlib import Path
d=Path(__file__).resolve().parent
s=(d.parent/'캐치볼-0.3-OLB3-검사.html').read_text()
s=s.replace('</html>','<script>'+(d/'height-experiment.js').read_text()+'</script></html>')
(d.parent/'캐치볼-0.3-OLB3-돌출실험.html').write_text(s)
