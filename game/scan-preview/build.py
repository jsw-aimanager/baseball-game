from pathlib import Path
import json

d=Path(__file__).resolve().parent
base=(d.parent/'캐치볼-0.3.html').read_text()
data=(d/'olb3-red.json').read_text()
js=(d/'preview.js').read_text()
html=base.replace('</html>','<script>const OLB3='+data+';\n'+js+'</script></html>')
(d.parent/'캐치볼-0.3-OLB3-검사.html').write_text(html)

points=json.loads(data)['points']
sample_count=512
state=0x0B13
samples=list(points[:sample_count])
for index,point in enumerate(points[sample_count:],sample_count):
    state=(1664525*state+1013904223)&0xffffffff
    slot=(state*(index+1))>>32
    if slot<sample_count:
        samples[slot]=point
asset={'source':'YCB 055_baseball_google_16k OLB3 red seam points; CC BY 4.0','points':samples}
(d/'olb3-force-samples.js').write_text(
    'window.OLB3SeamData='+json.dumps(asset,separators=(',',':'))+';\n'
)
