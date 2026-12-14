from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
folder=Path('rc2logs/check')
folder.mkdir(exist_ok=True)
for case in sys.argv[1:]:
 code=Path(case+'.py').read_text('utf-8-sig').replace('from bench083 import *','from bench083 import *\nout=Path("rc2logs/check")').replace("str(version)+'.html'","str(version)+('-RC2' if version==3 else '')+'.html'").replace("game/캐치볼-0.8.3.html","game/캐치볼-0.8.3-RC2.html")
 if case=='bench083':code=code.replace("ver+'.html'","ver+'-RC2.html'").replace("Path('evidence083')","Path('rc2logs/check')")
 argv=sys.argv
 sys.argv=[case]+{'test083':['inputs'],'retry083':['inputs'],'bench083':['3-8','3-16']}.get(case,[])
 try:exec(compile(code,case,'exec'),{'__name__':'__main__'})
 finally:sys.argv=argv