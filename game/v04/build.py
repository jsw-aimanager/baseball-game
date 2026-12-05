from pathlib import Path
import json

d = Path(__file__).resolve().parent
html = (d / 'index.in').read_text()
html = html.replace('<title>캐치볼 · 오후 훈련장</title>', '<title>캐치볼 · 오후 훈련장 0.4</title>')
html = html.replace(
    '포구 후 클릭하면 되던집니다.',
    '송구할 때 상대의 글러브나 몸을 보고 클릭 위치로 조준합니다. 마우스를 누른 시간으로 세기를 조절하고 놓으면 송구하며, 최대 1초 유지하면 최대 세기입니다. 환경설정에서 거리를 12~30m로 바꾸고 상대 반응시간을 조절할 수 있습니다. 손 전환 중 누르면 빠른 송구입니다. Space는 받는 중 스쿱에만 씁니다.',
)

data = json.loads((d.parent / 'scan-preview' / 'olb3-red.json').read_text())
points = data['points']
sample_count = 512
state = 0x0B13
samples = list(points[:sample_count])
for index, point in enumerate(points[sample_count:], sample_count):
    state = (1664525 * state + 1013904223) & 0xFFFFFFFF
    slot = (state * (index + 1)) >> 32
    if slot < sample_count:
        samples[slot] = point
samples = [
    [coordinate / sum(value * value for value in point) ** .5 for coordinate in point]
    for point in samples
]
seam_data = {
    'source': 'YCB 055_baseball_google_16k OLB3 red seam points',
    'license': 'CC BY 4.0',
    'points': samples,
}
if html.count('<script id="physics">') != 1:
    raise ValueError('Expected exactly one physics script insertion point')
html = html.replace(
    '<script id="physics">',
    '<script>window.OLB3SeamData=' + json.dumps(seam_data, separators=(',', ':')) +
    ';window.OLB3ForceSamples=window.OLB3SeamData.points;</script><script id="physics">',
)
throw_sources = [
    ('humanPitch', '../../lab/human.js'),
    ('throwPhysics', '../../lab/throw-physics.js'),
    ('throwAuto', '../../lab/throw-auto.js'),
]
anchor = '<script>/*GAME*/</script>'
if html.count(anchor) != 1:
    raise ValueError('Expected exactly one game script insertion point')
scripts = ''.join(
    '<script id="' + name + '">' + (d / path).read_text() + '</script>'
    for name, path in throw_sources
)
html = html.replace(anchor, scripts + anchor)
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
(d.parent / '캐치볼-0.4.html').write_text(html)
