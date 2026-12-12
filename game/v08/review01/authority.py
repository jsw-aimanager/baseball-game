"""Which chest is read? Displace just one scene node during the single aim read.
Restore it before any simulation advances. Do not modify flight or target values."""
from pathlib import Path
folder=Path(__file__).resolve().parent
code=(folder/'crouch_target.py').read_text().split('with sync_playwright() as api:')[0]
exec(code)
needle='(window.partnerAims??=[]).push'
assert source.count(needle)==1
source=source.replace(anchor,"""
 const oldBone=player.bones.chest,visualBone=humanBodies.player.body.skeleton.getBoneByName('Spine2');
 const node=window.TEST_NODE==='legacy'?oldBone:visualBone;
 const home=node.position.clone();
 node.position.y+=window.TEST_NODE==='control'?0:.25;
 node.updateWorldMatrix(true,true);
 """+anchor).replace('releaseProbe.root.position.copy(partner.root.position);',"""
 node.position.copy(home);node.updateWorldMatrix(true,true);
 releaseProbe.root.position.copy(partner.root.position);""")
assert source.count('node.position.copy(home)')==1
original=source
with sync_playwright() as api:
 b=api.chromium.launch(**browser_launch());out=[]
 for mode in ['pre','standing']:
  for node in ['control','legacy','skin']:
   source=original
   source=source.replace("const oldBone=","window.TEST_NODE='"+node+"';const oldBone=")
   r=trial(b,16,mode);r.pop('samples');r['node']=node;out.append(r)
   args.output.write_text(json.dumps(out,indent=1))
 b.close()
