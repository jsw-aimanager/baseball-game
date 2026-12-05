"""Build dependency-free HTML from the local, reviewed source files."""
from pathlib import Path

root = Path(__file__).resolve().parent
html = (root / 'index.html').read_text()
for name in ('physics.js', 'renderer-cpu.js', 'renderer.js', 'human.js', 'app.js', 'throw-physics.js', 'throw-auto.js', 'throw-ui.js'):
    source = (root / name).read_text()
    if '</script' in source.lower():
        raise ValueError(f'Unsafe inline script terminator in {name}')
    html = html.replace(f'<script src="{name}"></script>', '<script>\n' + source + '\n</script>')
for name in ('실험실.html', '실험실-송구-0.2.html'):
    (root / name).write_text(html)
print('Built standalone HTML,', len(html.encode()), 'bytes')
