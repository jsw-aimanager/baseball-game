from pathlib import Path
base=Path(__file__).parent.resolve()
__file__=str(base.parent/'locked_real.py')
code=Path(__file__).read_text().replace('await p.evaluate(capture)',"""await p.evaluate('''()=>{window.timeline=[];
 function read(){let s=V06.snapshot;if(s.sim>0)timeline.push([performance.now(),s.sim,s.owner,s.phase,s.p,s.stance,V06.humanBodies.player.metrics().feet]);requestAnimationFrame(read)}read()}''')""")
code=code[:code.index(' data=await p.evaluate')] +code[code.index(' r.update(await'):]
code=code.replace("await p.keyboard.press(key)","await p.keyboard.press(key)").replace("   await interval(p.mouse.down,p.mouse.up,850)","""   await p.keyboard.down('ArrowUp');await wait('V06.snapshot.view.pitch<.08');await p.keyboard.up('ArrowUp')
   await p.wait_for_timeout(450);await shot('raised')
   await interval(p.mouse.down,p.mouse.up,850)""")
exec(code)
