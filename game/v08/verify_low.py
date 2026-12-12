"""Keep production mechanics, lower partner speed through the existing setting.
Press C after release with a controlled interval between real keyboard events."""
from pathlib import Path
import os
os.environ['LOCKED']='1'
os.environ['CASES']='[[16,0,0,0]]'
source_text=Path(__file__).with_name('verify_range.py').read_text()
source_text=source_text.replace(" p.select_option('#shadow-mode'", """ p.evaluate("v=>document.querySelector('#pitch-partner-speed').value=v",os.environ['SPEED'])
 p.select_option('#shadow-mode'""")
source_text=source_text.replace(" advance({8:520,16:960,28:1720}[d])",""" advance(120)
 p.keyboard.down('c')
 if os.getenv('LOW_SHIFT'):
  advance(1090)
  p.keyboard.press('Shift')
 advance(2100)
 p.keyboard.up('c')""")
source_text=source_text.replace('return dict(locked=',"return dict(speed=int(os.environ['SPEED']),cAt=120,locked=")
exec(source_text)
