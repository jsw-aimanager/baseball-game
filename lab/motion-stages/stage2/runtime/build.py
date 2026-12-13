from pathlib import Path
import json, re
root=Path(__file__).resolve().parent
files=root.parent.parent
source=json.loads((files/'stage2/suite-v6-legacy.json').read_text())
source={k:v for k,v in source.items() if k in ('walk','start','stop')}
for k,file in [('turnLeft','left-turn'),('turnRight','right-turn'),('continuous','continuous')]:
 source[k]=json.loads((root/(file+'.json')).read_text())
def inline(file):
 return re.sub(r'^import .*;\n','',(root/file).read_text(),flags=re.M).replace('export ', '')
page=(root/'shell.html').read_text()
for k,v in dict(source=json.dumps(source,separators=(',',':')),model=(files/'stage1/neutral.json').read_text(),
 engine=(files.parents[1]/'game/v05-release/vendor/three.module.js').read_text(),decide=inline('../../stage3/decision.mjs'),runtime=inline('support.mjs')+'\n'+inline('runtime.mjs'),sources=inline('sources.mjs'),app=(root/'app.js').read_text()).items():
 assert '</script' not in v.lower()
 page=page.replace('@@'+k+'@@',v)
(root/'캐치볼-모션-이동-실시간검사.html').write_text(page)
