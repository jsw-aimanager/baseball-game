// A late animation frame can be replaying time before the key was pressed.
// Leave the 2 ms integrator unchanged. Apply new input only from its own tick.
const timedInput=(()=>{
 const arrows=[];
 let pendingPick=null;
 const at=e=>Math.max(sim,clock(e.timeStamp));
 function arrow(e,down){
  if(menuState!=='play'||!e.code.startsWith('Arrow'))return;
  // A stalled renderer may deliver an entire tap between consecutive ticks.
  // Keep its measured duration if its press has not been simulated at all.
  const previous=arrows.findLast(item=>item.code===e.code);
  const stamp=clock(e.timeStamp);
  let time=Math.max(sim,stamp,previous?.time??0);
  if(!down && previous?.down)time=Math.max(time,previous.time+stamp-previous.stamp);
  arrows.push({code:e.code,down,time,stamp});
  arrows.sort((a,b)=>a.time-b.time);
 }
 function pickup(e){
  if(ball.owner||pendingPick||pick)return;
  pendingPick={time:at(e),hand:e.code==='KeyQ'?'bare':'glove',target:ball};
 }
 function cancel(){
  if(pick||pendingPick){
   log('pickup-cancel',{queued:!!pendingPick});
   pendingPick=null;pick=null;
  }
 }
 function advance(){
  while(arrows.length && arrows[0].time<=sim){
   const item=arrows.shift();
   if(item.down)lookKeys.add(item.code);else lookKeys.delete(item.code);
  }
  if(pendingPick && pendingPick.time<=sim){
   const job=pendingPick;pendingPick=null;
   if(job.target===ball && !ball.owner)requestPickup(job.hand);
  }
 }
 function clear(){arrows.length=0;pendingPick=null;lookKeys.clear()}
 return {arrow,pickup,cancel,advance,clear};
})();
