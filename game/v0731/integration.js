const humanBodies = {
 player:makeHuman(player,0x2f5477,true),
 partner:makeHuman(partner,0xa34242,false)
};
const arms=humanBodies.player.arms;
let humanPoseTime=-1;
function poseHumans(){
 if(humanPoseTime===sim)return;
 const reset=humanPoseTime<0||sim<humanPoseTime;
 const dt=reset?.016:Math.min(.064,(sim-humanPoseTime)/1000);
 humanPoseTime=sim;
 for(const side of ['player','partner']){
  const a=actors[side],action=a.action;
  const elapsed=action?(sim-action.at)/1000:0;
  const phase=action?.kind==='delivery'?Math.min(.999999,elapsed/(action.duration||.85)):0;
  const jump=side==='player'?Math.max(0,2.73*(sim-jumpAt)/1000-4.903325*((sim-jumpAt)/1000)**2):0;
  humanBodies[side].pose({
   dt,reset,phase,power:action?.power||.5,low:a.low||0,fielding:a.pickForm||0,
   jump:Math.min(.38,jump),short:!!(action?.lowDelivery||action?.shortDelivery),
   hasBall:ball.owner===side&&ball.attachment==='bare',
   gripGoal:ball.owner===side&&ball.attachment==='bare'?ball.p:null,
   released:!!action?.released && sim>ball.releasedAt,
   activeHand:action?.kind==='extract'||action?.kind==='recover'||
     (side==='player'&&pick?.hand==='bare')||(side==='partner'&&aiPicking&&aiPickHand==='bare'),
   headPitch:side==='player'?-cameraLook:0
  });
 }
}
