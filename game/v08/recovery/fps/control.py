from pathlib import Path
import os
__file__=str(Path(__file__).resolve().parents[2]/'verify_range.py')
os.environ['LOCKED']='1'
os.environ['CASES']='[[16,0,0,0],[16,0,0,500],[16,0,0,1152],[16,0,0,1300],[16,0,0,-1]]'
s=Path(__file__).read_text().replace(" p.select_option('#shadow-mode'",''' p.evaluate("document.querySelector('#pitch-partner-speed').value=60;document.querySelector('#control-partner-rightCm').value=-13")
 p.select_option('#shadow-mode' ''').replace(' if shift:\n  advance(shift)',""" advance(120)
 if shift==-1:
  p.keyboard.press('Space')
  height=[]
  for i in [120,200,320,398,516,710]:
   advance(i);height.append(p.evaluate('V06.snapshot.stance.eye[1]'))
  print('Space',height,flush=True)
 else:p.keyboard.down('c')
 if shift>0:
  advance(shift)""").replace('advance({8:520,16:960,28:1720}[d])','advance(1600)')
exec(s)
