from pathlib import Path
s=Path('panel2.html').read_text()
for k,f in dict(motion='suite-v6-legacy.json',neutral='../stage1/neutral.json',three='three.module.js',ui='nightly-0600/ui6.js').items():
 t=Path(f).read_text();assert '</script' not in t.lower(),f
 s=s.replace('@@'+k+'@@',t)
Path('캐치볼-모션-2단계-접지-v6.html').write_text(s)
