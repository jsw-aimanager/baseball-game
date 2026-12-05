from pathlib import Path
d = Path(__file__).resolve().parent
html = (d / 'index.in').read_text()
for key, path in [('PHYSICS', '../../lab/physics.js'), ('CPU', '../../lab/renderer-cpu.js'), ('GPU', '../../lab/renderer.js'), ('MODEL', 'model.js'), ('GAME', 'game.js')]:
    source = (d / path).read_text()
    if key == 'PHYSICS':
        # Specialize only the game's air-force input, including the Worker copy.
        entry = 'function forces(v,q,p){'
        if source.count(entry) != 1:
            raise ValueError('Review the game wind adapter against the lab force API')
        source = source.replace(entry, '''function forces(groundVelocity,q,p){
    const v=p.wind ? groundVelocity.map((speed,i)=>speed-p.wind[i]) : groundVelocity;''')
    if key == 'PHYSICS':
        source = source.replace('function step(state,h,p){', """function step(state,h,p){
    const next=airStep(state,h,p);
    if(!p.ground || next.p[1]>=R || next.v[1]>=0)return next;
    let lo=0,hi=h;
    for(let i=0;i<16;i++){const mid=(lo+hi)/2;if(airStep(state,mid,p).p[1]>R)lo=mid;else hi=mid}
    const hit=airStep(state,hi,p);hit.p[1]=R;
    hit.v=[hit.v[0]*.84,-hit.v[1]*.48,hit.v[2]*.84];
    return airStep(hit,h-hi,p);
  }
  function airStep(state,h,p){""")
        source = source.replace('endZ<-.7', 'endZ< -1.12')
    if key == 'GPU':
        # Recenter the projected mesh inside the small compositing canvas.
        for axis in 'xy':
            term = 'focal*point.' + axis
            assert source.count(term) == 1
            source = source.replace(term, 'focal*(point.'+axis+'-center.'+axis+'/center.z*point.z)')
    html = html.replace('/*' + key + '*/', source)
(d.parent / '캐치볼-0.3.html').write_text(html)
