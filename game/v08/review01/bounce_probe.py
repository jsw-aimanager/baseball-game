"""Keep vertical aim constant. Use a right arrow key tap for the lateral control."""
import os,sys
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parents[1]/'v0721/tests'))
verify=folder.parent/'verify_stance.py'
code=verify.read_text().replace("Path(__file__)","verify")
code=code.replace(" if walk:\n  p.keyboard.down('d');commands.append((120+walk,'d'))"," if walk:\n  p.keyboard.down('ArrowRight');commands.append((120+walk,'ArrowRight'))")
code=code.replace('walk=walk,caught=caught','rightMs=walk,caught=caught')
os.environ['CASES']='[["lateral-0",50,800,0,0],["lateral-80",50,800,0,80],["lateral-180",50,800,0,180],["lateral-early",50,800,400,0],["lateral-shift",50,800,1520,0]]'
__file__=str(verify)
exec(code)
