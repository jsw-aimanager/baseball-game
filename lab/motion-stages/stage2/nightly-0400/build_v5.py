from pathlib import Path
s=Path('panel2.html').read_text()
for k,f in dict(motion='suite-v5.json',neutral='../stage1/neutral.json',three='three.module.js',ui='ui2.js').items():
 t=Path(f).read_text();assert '</script' not in t.lower(),f
 s=s.replace('@@'+k+'@@',t)
Path('캐치볼-모션-2단계-접지-v5.html').write_text(s)
