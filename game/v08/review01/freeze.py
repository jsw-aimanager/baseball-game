"""Start or release C after partner preparation but before release, via keyboard."""
from pathlib import Path
folder=Path(__file__).resolve().parent
code=(folder/'crouch_target.py').read_text().split('with sync_playwright() as api:')[0]
anchor=" if mode=='pre':p.keyboard.down('c')"
assert code.count(anchor)==1
exec(code.replace(anchor,""" if mode in ('pre','rise'):p.keyboard.down('c')
 if mode in ('late','rise'):
  p.evaluate('''async()=>{for(let i=0;i<2000;i++){
    if(window.partnerAims?.length)return;
    window.oneTestStep()
  }throw Error('prepare not seen')}''')
  (p.keyboard.up if mode=='rise' else p.keyboard.down)('c')
  assert p.evaluate("!V06.trace.some(e=>e.type==='release')")""").replace("if mode!='standing':","if mode not in ('standing','rise'):"))
source=source.replace('window.samples=[];', 'window.samples=[];window.oneTestStep=()=>step(.002);')
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());results=[]
 for d in [16,8,28]:
  for mode in ['standing','late','pre','rise']:
   r=trial(b,d,mode)
   results.append(r);args.output.write_text(json.dumps(results,separators=(',',':')))
   if mode in ['late','rise']:
    prev=results[-2]
    for k in ['p','v','w','q']:
     assert prev['release'][k]==r['release'][k],(d,mode,k)
    common={v['ms']:v['p'] for v in prev['samples']}
    assert all(common[s['ms']]==s['p'] for s in r['samples'] if s['ms'] in common)
 b.close()
