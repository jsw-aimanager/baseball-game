"""Integrate fielding into the audited pose and simulation before packaging."""
from pathlib import Path


def span(src, start, end, replacement):
    if src.count(start) != 1:
        raise ValueError("Missing or duplicate fielding anchor " + start)
    a = src.index(start)
    return src[:a] + replacement + src[src.index(end, a):]


def rig(h, one):
    h = one(h, 'function pose({dt, handCm',
        'function pose({dt, fieldGoal=null,fieldLean=0, handCm')
    h = one(h, '-.025 - load + jump',
        '-.025 - load - .04*fieldLean + jump')
    h = one(h, 'pelvis.rotation.set(-.15*load',
        'pelvis.rotation.set(-.95*fieldLean-.15*load')
    h = one(h, 'byName.Neck.rotation.set(.20*load',
        'byName.Neck.rotation.set(.35*fieldLean+.20*load')
    h = one(h, 'byName.Head.rotation.set(.24*load',
        'byName.Head.rotation.set(.22*fieldLean+.24*load')
    h = one(h, "            const shoulder = byName[side+'Shoulder'];",
        """
            if(!right && fieldGoal?.bare){
                const rest=at(vec(.32,.46,-.18));
                handGoal.lerp(rest,fieldGoal.mix);
            }
            if(fieldGoal && (right===fieldGoal.bare)){
                const offset=right ? socket.clone().multiplyScalar(rig.root.scale.x).applyQuaternion(handQ)
                    : p(rig.pocket).sub(p(legacy));
                handGoal.lerp(fieldGoal.position.clone().sub(offset),fieldGoal.mix);
            }
            const shoulder = byName[side+'Shoulder'];""")
    return one(h, 'return {pose, root, body, arms, metrics, handContact, chestAim,',
        "return {pose, root, body, arms, metrics, feetDown:()=>footStage.Left==='support'&&footStage.Right==='support', handContact, chestAim,")


def simulation(src, one):
    here = Path(__file__).resolve().parent
    src = one(src, 'humanBodies[side].pose({handCm:',
        """humanBodies[side].pose({
   fieldGoal:a.fieldGoal,fieldLean:a.fieldLean||0,handCm:""")
    src = one(src, 'const scoop=picking&&!a.crouchOverride?a.low:0;',
        'const scoop=picking?a.low:0;')
    src = one(src, 'const pickupHand=trying?pick.hand:otherPicking?aiPickHand:null;',
        """const pickupHand=trying?pick.hand:otherPicking?aiPickHand:null;
 const reachBlend=smooth((a.pickForm-.16)/.8);
 const closeLow=picking?1:0;
 if(!read)a.fieldLean=(a.fieldLean||0)+(closeLow*reachBlend-(a.fieldLean||0))*(1-Math.exp(-dt*(picking?20:8)));
 if(read){
  a.fieldLean??=0;a.fieldLean+=T.MathUtils.clamp(read.lean-a.fieldLean,-dt*3,dt*4);
  const prev=a.fieldGoal?.position||contactFrame('partner').position;
  const shift=read.goal.clone().sub(prev).clampLength(0,dt*3.6);
  a.fieldGoal={bare:false,position:prev.clone().add(shift),mix:1};
 }else if(picking){
  a.fieldGoal={bare:pickupHand==='bare',position:ball.p.clone().setY(Math.max(.065,ball.p.y)),mix:reachBlend};
 }else if(a.fieldGoal){
  a.fieldGoal.mix*=Math.exp(-dt*10);
  if(a.fieldGoal.mix<.005)a.fieldGoal=null;
 }""")
    src = one(src, 'a.rearOverlap=null}shiftKeys',
        'a.rearOverlap=null;a.fieldGoal=null;a.fieldLean=0;a.clearStep=null;a.plantedAt=0}aiPicking=0;shiftKeys')
    src = span(src, ' if(aiPicking)chasePoint=', ' if(pick&&sim>pick.until)',
        (here / 'field-pursuit.js').read_text(encoding='utf-8'))
    src = one(src, "if(ball.phase==='rest')aiPickHand='bare'",
        '')
    src = one(src, "if(side==='partner')aiReturning=false;",
        "if(side==='partner'){aiReturning=false;aiPicking=0;actors.partner.plantedAt=0;}")
    src = one(src, "fieldLow=side==='partner'&&!ball.owner&&ball.lastThrower!==side&&ball.p.y<.8&&ball.p.clone().setY(0).distanceTo(r.root.position.clone().setY(0))<2.5?1:0",
        'fieldLow=read?.low||0')
    src = one(src, ' const manualLow=side',
        """ const read=side==='partner'&&!ball.owner&&ball.lastThrower==='player'&&!otherPicking?readHop(r):null;
 const manualLow=side""")
    src = span(src, "  if(side==='partner'&&ball.lastThrower!==side&&!ball.owner){", '\n }\n if(a.reflex)',
        """  if(read){
   target.copy(read.goal);
   normal.copy(read.normal);
  }""")
    src = one(src, 'function updateRig(side,dt){',
        (here / 'field-hop.js').read_text(encoding='utf-8') + 'function updateRig(side,dt){')
    src = one(src, "const legal=ball.phase==='rest'?!!request:frontEntry&&incoming&&ball.v.length()>.05;",
        """const lowRoll=ball.phase==='rolling'&&ball.v.length()<1.6;
 const previousPick=priorGround?.[side];
 const groundPick=lowRoll&&(request||ball.v.length()<=.10);
 const legal=ball.phase==='rest'?!!request:groundPick?
   !!request&&ball.p.distanceToSquared(socket.position)<ball.prev.distanceToSquared(previousPick||socket.position):
   frontEntry&&incoming&&ball.v.length()>.05;""")
    src = one(src, ' if(ticks%4===0||humanPoseTime<0)syncVisibleStep(h);',
        """ const priorGround=!ball.owner&&ball.phase==='rolling'?{
   player:pick&&contactFrame('player',pick.hand).position,
   partner:aiPicking&&contactFrame('partner',aiPickHand).position}:null;
 if(ticks%4===0||humanPoseTime<0)syncVisibleStep(h);""")
    src = one(src, "}else if(ball.owner==='player'&&aiReturning){const delta=aiHome.clone().sub(partner.root.position);aiVel.lerp(delta.length()>.2?delta.normalize().multiplyScalar(1.5):new T.Vector3(),1-Math.exp(-h*6));partner.root.position.addScaledVector(aiVel,h)}else aiVel.multiplyScalar(Math.exp(-h*8));",
        """}else if(ball.owner==='player'&&aiReturning){
  const delta=aiHome.clone().sub(partner.root.position).setY(0);
  const far=delta.length()>.85, face=far?delta:playerPos.clone().sub(partner.root.position);
  const turn=wrap(Math.atan2(-face.x,-face.z)-aiYaw);
  aiYaw+=T.MathUtils.clamp(turn,-h*4.2,h*4.2);
  if(delta.length()>.20&&(!far||Math.abs(turn)<.68))delta.setLength(Math.min(1.5,delta.length()*3));
  else delta.set(0,0,0);
  aiVel.lerp(delta,1-Math.exp(-h*8));partner.root.position.addScaledVector(aiVel,h)
 }else aiVel.multiplyScalar(Math.exp(-h*8));""")
    return src
