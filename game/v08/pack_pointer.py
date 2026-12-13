from pathlib import Path
import subprocess,zipfile,tempfile,hashlib,sys
here=Path(__file__).resolve().parent
game=here.parent
root=game.parent
with zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED) as z:
 files=[game/'캐치볼-0.7.3.html',game/'v0721/tests/browser_setup.py']
 files+=[game/'v0731'/n for n in ['build.py','human.js','integration.js','mpfb-player.json','render_viewport.js','LICENSE.MPFB-ASSETS.md']]
 files+=[root/f for f in subprocess.check_output(['git','ls-files','-z','game/v08'],cwd=root).decode().split('\0') if f]
 for f in files:z.write(f,f.relative_to(root))
 z.writestr('README.txt','game/v08/POINTER.md 참고. 빌드 명령은 python game/v08/build_contact.py --output pointer.html 입니다.\n')
 z.writestr('commit.txt',subprocess.check_output(['git','rev-parse','HEAD'],cwd=root))
with tempfile.TemporaryDirectory() as tmp:
 with zipfile.ZipFile(sys.argv[1]) as z:
  assert z.testzip() is None
  z.extractall(tmp)
 out=Path(tmp)/'pointer.html'
 subprocess.run([sys.executable,'game/v08/build_contact.py','--output',str(out)],cwd=tmp,check=True)
 assert out.read_bytes()==(here/'pointer.html').read_bytes()
 print('verified',hashlib.sha256(out.read_bytes()).hexdigest())
