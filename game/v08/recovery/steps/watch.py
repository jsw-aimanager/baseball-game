from pathlib import Path
import sys, json
here=Path(__file__).resolve().parent
src=Path(sys.argv[2]).read_text()
dest=here/(sys.argv[4].split('/')[-1]+'.html')
dest.write_text(src.replace('root.addScaledVector(aiVel,h);','''root.addScaledVector(aiVel,h);
 if(ball.lastThrower==='player'&&ad<4&&ticks%5===0){
 (window.track??=[]).push([sim,ad,aiVel.dot(new T.Vector3(-Math.sin(aiYaw),0,-Math.cos(aiYaw))),aiPicking,ball.phase,arr(root),arr(ball.p),aiYaw,aiVel.length(),actors.partner.pickForm]);}'''))
sys.argv[2]=str(dest)
__file__=str(here.parent/'locked_real.py')
exec(Path(__file__).read_text().replace('timeline,events,trace:', 'track:window.track,timeline,events,trace:'))
