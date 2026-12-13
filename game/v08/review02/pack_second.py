"""Package the reviewed build dependencies and both sets of measurements. Verify the rebuild."""
import sys,hashlib,tempfile,zipfile,subprocess
from pathlib import Path
folder=Path(__file__).resolve().parent
root=folder.parents[2]
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
dest=Path(sys.argv[1])
candidate=Path(sys.argv[2])
listed=git('ls-files','-z','game/v08','lab/motion-stages/stage2/runtime').decode().split('\0')
paths={root/v for v in listed if v}
paths.update([root/'game/캐치볼-0.7.3.html',root/'game/v0721/tests/browser_setup.py'])
paths.update(root/'game/v0731'/v for v in ['build.py','human.js','integration.js','mpfb-player.json','render_viewport.js','LICENSE.MPFB-ASSETS.md'])
paths.update(v for v in folder.iterdir() if v.suffix=='.json')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(paths):z.write(f,f.relative_to(root))
 z.writestr('README.txt','game/v08/control-tests/README.md 및 game/v08/review02/RESULTS.md 참고. python game/v08/build_contact.py --output test.html\n')
 z.writestr('local.txt',git('rev-parse','HEAD','HEAD^{tree}'))
 z.writestr('sha256.txt',hashlib.sha256(candidate.read_bytes()).hexdigest()+'  test.html\n')
with tempfile.TemporaryDirectory() as d:
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None
  z.extractall(d)
 out=Path(d)/'test.html'
 subprocess.run([sys.executable,'game/v08/build_contact.py','--output',str(out)],cwd=d,check=True)
 assert out.read_bytes()==candidate.read_bytes()
 print(hashlib.sha256(out.read_bytes()).hexdigest(),dest.stat().st_size)
