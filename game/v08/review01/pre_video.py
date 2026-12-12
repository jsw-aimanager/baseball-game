"""Press C before the first prepare event. Same mouse offset in both views."""
from pathlib import Path
import sys
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
code=(folder.parent/'record_stance.py').read_text()
code=code.replace("  p.keyboard.down('c')\n","").replace("  p.evaluate('document.exitPointerLock()", "  p.keyboard.down('c')\n  p.evaluate('document.exitPointerLock()")
code=code.replace("value=60}","value=64}").replace('p.mouse.move(x,y+90)','p.mouse.move(x,y+int(os.environ.get("AIM_PIXELS","172")))')
code=code.replace("['release','pocket-contact'","['prepare','release','pocket-contact'")
code=code.replace("out/(mode+'.webm')","out/(args.output.stem+'-'+mode+'.webm')")
exec(code)
