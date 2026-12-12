// C changes the stance, not the ball target. For a bent stance let the
// arm sweep vertically with camera pitch. The visible arm's existing IK
// retains the final say on reach; never move the contact volume separately.
function lowReadyHeight(human,pitch){
 const wrist=human.leftWrist,elbow=wrist.parent;
 const arm=(elbow.position.length()+wrist.position.length())*player.root.scale.x;
 const drop=Math.sin(.89*pitch)*arm;
 return eye6().y-.08-drop;
}
