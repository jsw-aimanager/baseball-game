from pathlib import Path
import sys
here=Path(__file__).resolve().parent
# Keep training input on the unmodified FPS camera through release.
src=(here/'watch.py').read_text().replace('sys.argv[2]=str(dest)',"""dest.write_text(dest.read_text().replace('renderer.render(scene6,camera)},get snapshot()', '''if(ball.lastThrower==='player'&&stage!=='ready'){
 const a=partner.root.position;
 camera.position.set(a.x+2.8,1.05,a.z+.85);camera.lookAt(a.x,.85,a.z);camera.layers.set(0);camera.fov=46;camera.updateProjectionMatrix();
 partner.root.visible=ballMesh.visible=true;
}renderer.render(scene6,camera)},get snapshot()'''))
sys.argv[2]=str(dest)""")
src=src.replace("exec(Path(__file__).read_text()",'''exec(Path(__file__).read_text().replace("fill('#distanceNumber','16')","fill('#distanceNumber','8')").replace("if key!='return':","if key=='return':").replace("'파트너의 투구'","'나의 송구'").replace("pitch-partner-speed','40'","pitch-player-speed',str(angle)").replace("if angle>0","if False").replace('await interval(lambda:p.keyboard.down(arrow),lambda:p.keyboard.up(arrow),abs(angle))','pass').replace("await interval(p.mouse.down,p.mouse.up,power)","await p.mouse.click(285,210,delay=power)").replace("sent+14500","sent+5500").replace("timeout=55000","timeout=90000")''')
exec(src)
