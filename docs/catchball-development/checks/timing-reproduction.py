"""Pure arithmetic reproduction of view.js:65, not a game/runtime fix."""
from pathlib import Path
import json
H=.002
def schedule(hz,seconds=10):return [1/hz]*round(hz*seconds)
schedules={str(hz)+'Hz':schedule(hz) for hz in [60,120,144]}
schedules['jitter']=[.004,.011,.007,.017,.006]*200
schedules['spikes']=[1/120]*120+[.1,.25]+[1/144]*144
out={}
for label,frames in schedules.items():
 old=0;new=0;acc=0;clipped=0
 for elapsed in frames:
  delta=min(.1,max(0,elapsed));clipped+=elapsed-delta
  while delta>=H:old+=H;delta-=H
  acc+=elapsed
  while acc+1e-12>=H:new+=H;acc-=H
 assert abs(sum(frames)-new-acc)<1e-9
 assert -1e-9<=acc<H+1e-9
 out[label]={'inputSeconds':sum(frames),'currentSimulatedSeconds':old,'currentLostSeconds':sum(frames)-old,'clampDiscardSeconds':clipped,'proposedAccumulatorSimulatedSeconds':new,'proposedRemainderSeconds':acc}
r={'kind':'code-arithmetic-only','source':'game/v05-unified/view.js:65 at 953ed91','runtimeOrDeviceMeasurement':False,'results':out,'note':'Accumulator comparison is a pure model, not implemented game code. No backlog processing budget is simulated.'}
Path(__file__).with_name('timing-reproduction.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(out))
