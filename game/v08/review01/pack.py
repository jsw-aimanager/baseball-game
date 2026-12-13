"""Bundle source and raw verification data and test a clean offline rebuild."""
from pathlib import Path
import os,sys,zipfile,subprocess,tempfile,hashlib
here=Path(__file__).resolve().parent
game=here.parents[1]
root=game.parent
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
package=Path(sys.argv[1])
candidate=Path(sys.argv[2])
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
 files={game/'캐치볼-0.7.3.html',game/'v0721/tests/browser_setup.py'}
 files.update(game/'v0731'/f for f in ('build.py','human.js','integration.js','mpfb-player.json','render_viewport.js','LICENSE.MPFB-ASSETS.md'))
 files.update(root/f for f in git('ls-files','-z','game/v08','lab/motion-stages/stage2/runtime').decode().split('\0') if f)
 files.update(f for f in here.iterdir() if f.suffix in {'.mp4','.png','.json','.webm','.py'} and ('-base' in f.name or 'base-' in f.name or f.name in {'sweep.json','chest-next.json','initial-build.py'}))
 files.update(f for f in (here/'exact').iterdir() if f.suffix in {'.webm','.json','.log'})
 for f in sorted(files):
  if f.is_file():z.write(f,f.relative_to(root))
 z.writestr('README.txt','game/v08/review01/RESULTS.md 및 README.md 참고. python game/v08/build_contact.py --output test.html\n')
 z.writestr('local.txt',git('rev-parse','HEAD','HEAD^{tree}'))
 z.writestr('sha256.txt',hashlib.sha256(candidate.read_bytes()).hexdigest()+'  test.html\n')
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(package) as z:
  assert z.testzip() is None
  z.extractall(tmp)
 out=Path(tmp)/'test.html'
 subprocess.run([sys.executable,'game/v08/build_contact.py','--output',str(out)],cwd=tmp,check=True)
 assert out.read_bytes()==candidate.read_bytes()
 print('offline rebuild',hashlib.sha256(out.read_bytes()).hexdigest(),package.stat().st_size)
