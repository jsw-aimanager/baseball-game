"""Validate the original test outputs and save compact evidence. Run from game/v08."""
import json,sys
from pathlib import Path
out=Path(__file__).parent
def load(path):return json.loads(Path(path).read_text())
live=load(sys.argv[1])
assert [r['distance'] for r in live]==[8,16,28]
for r in live:
 assert not r['errors'] and not r.get('failure') and r['returns']==1
 assert all(t['socketError']==0 for t in r['trace'] if t['type']=='release')
assert {'grip-cancel','grip-apply','grip-release','grip-first-step'}<={t['type'] for t in live[0]['trace']}
stance=load(sys.argv[2])
assert [(r['name'],r['caught'],r['near']['phase']) for r in stance]==[
 ('neutral',False,'flight'),('aim',True,'flight'),('early',False,'flight'),
 ('shift',True,'flight'),('far',False,'flight'),('bounce',False,'bounce'),('roller',False,'rolling')]
rear=load(out/'rear.json')
assert len(rear)==10 and all(r['pass'] for r in rear)
for r in stance:r.pop('samples')
for r in live:r.pop('events')
(out/'regression.json').write_text(json.dumps(dict(live=live,stance=stance),separators=(',',':')))
print('PASS')
