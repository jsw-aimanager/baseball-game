from pathlib import Path
d=Path(__file__).resolve().parent
base=(d.parent/'캐치볼-0.3.html').read_text()
data=(d/'olb3-red.json').read_text()
js=(d/'preview.js').read_text()
html=base.replace('</html>','<script>const OLB3='+data+';\n'+js+'</script></html>')
(d.parent/'캐치볼-0.3-OLB3-검사.html').write_text(html)
