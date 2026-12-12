"""Keep the live keyboard, pointer, and timing route. Observe both receiving gloves."""
from pathlib import Path
import sys
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent))
from verify_pointer import *
orig=setup
anchor=' if(distance<.65&&ticks'
assert source.count(anchor)==1
source=source.replace(anchor,"""
 if(!window.depths){window.depths=[];window.gloves={}}
 const now={s:socket.position.clone(),n:normal.clone(),t:sim},old=window.gloves[side]??now;
 window.gloves[side]=now;
 if(distance<.22){
  const d=(p,o,n)=>p.clone().sub(o).dot(n);
  window.depths.push({side,phase:ball.phase,sim,dt:sim-old.t,old:d(ball.prev,old.s,old.n),
    from:d(ball.prev,now.s,now.n),to:d(ball.p,now.s,now.n),prev:arr(ball.prev),ball:arr(ball.p),
    dot:ball.v.dot(normal),start:arr(old.s),socket:arr(now.s),oldNormal:arr(old.n),normal:arr(now.n),
    radius,distance,move:old.s.distanceTo(now.s),turn:old.n.angleTo(now.n),hit:legal&&distance<radius});
 }
"""+anchor)
import inspect
code=inspect.getsource(orig).replace('p.goto(args.candidate.resolve().as_uri())',"""p.route('**/*',lambda route:route.fulfill(status=200,content_type='text/html',body=source) if route.request.url==url else route.abort())
 p.goto(url)""")
exec(code)
play=(folder.parent/'verify_pointer_play.py').read_text().split('from verify_pointer import *')[1]
play=play.replace(' p.close();return row',""" row['depths']=p.evaluate('window.depths||[]')
 p.close();return row""")
exec(play)
