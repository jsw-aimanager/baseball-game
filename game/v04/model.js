// Design ranges for a standing partner, not measured athlete parameters.
function release(seed, pressure=.25, skill=.72) {
  let state=seed>>>0;
  function random(){state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296}
  const noise=()=>random()-random();
  const gain=skill*(.7-.35*pressure+.18*noise());
  function residual(width){
    const planned=noise()*(.64+.20*pressure);
    const estimate=planned+.16*noise();
    const correction=Math.max(-.42,Math.min(.42,gain*estimate));
    return width*(planned-correction+.16*noise());
  }
  const drive=residual(1); // common pre-release acceleration impulse
  return {rx:-.28+residual(.10),ry:1.72+residual(.11),extension:1.25+residual(.15),
    yaw:.94+residual(3),pitch:8.8+residual(2.6)+.3*drive,
    speed:77*(1+.035*drive+residual(.015)),rpm:1080+residual(165),
    axis:7+residual(15),gyro:10+residual(12),phase:360*random(),preset:'four',
    seamOn:true,seam:.07+residual(.015),drag:.34+residual(.025),tx:0,ty:1.45};
}
// Wind is sampled in pitch order, independent of render or Worker timing.
function pitchConditions(session,index,windOn=true,lowToss=true,settings=null){
  const seed=(session+index)>>>0;
  const p=release(seed);
  if(settings){
    const clamp=(value,min,max)=>Math.max(min,Math.min(max,value)),wrap=(value,min,max)=>((value-min)%(max-min)+(max-min))%(max-min)+min;
    p.speed=clamp(settings.speed*p.speed/77,38,189);
    p.rpm=clamp(settings.rpm+p.rpm-1080,0,5500);
    p.axis=wrap(settings.axis+p.axis-7,-180,180);
    p.gyro=clamp(settings.gyro+p.gyro-10,-90,90);
    const phaseOffset=((p.phase-180+540)%360)-180;p.phase=wrap(settings.phase+phaseOffset,0,360);
    p.rx=clamp(settings.rx+p.rx+.28,-2,2);
    p.ry=clamp(settings.ry+p.ry-1.72,.5,3);
    p.extension=clamp(settings.extension+p.extension-1.25,0,3);
    p.drag=clamp(settings.drag+p.drag-.34,0,.7);
    p.seam=clamp(settings.seam+p.seam-.07,0,.2);
    if(Number.isFinite(settings.distance))p.distance=settings.distance;
  }
  p.ground=true;
  if(lowToss&&index%4===3)p.pitch-=index%8===3?4.4:5.55; // occasional low partner toss
  function signedHash(key){
    let x=Math.imul(key^(key>>>16),0x21f0aaad);
    x=Math.imul(x^(x>>>15),0x735a2d97);
    return ((x^(x>>>15))>>>0)/2147483648-1;
  }
  if(lowToss){
    p.power=.8+.2*(signedHash(seed^0x51ed270b)+1)/2;
    p.speed*=p.power;
  }
  const slow=[.32,.06,.18],gust=[.055,.015,.035];
  p.wind=slow.map((amplitude,axis)=>{
    const salt=Math.imul(axis+1,0x9e3779b1);
    const phase=Math.PI*signedHash(session^salt);
    const drift=amplitude*Math.sin(phase+index*(.14+.03*axis));
    return windOn ? drift+gust[axis]*signedHash(seed^~salt) : 0;
  });
  return p;
}
function aimAtTarget(p,x,y){
  if(![x,y,p.distance,p.rx,p.ry,p.extension,p.yaw,p.pitch,p.tx,p.ty].every(Number.isFinite))throw Error('상대 조준 입력 오류');
  const range=p.distance+1.25-p.extension-(Number.isFinite(p.targetZ)?p.targetZ:0);
  const horizontal=(height,speed,distance=range)=>{
    const v=speed/3.6,g=9.80665,term=g*distance*distance+2*(height-p.ry)*v*v,disc=v**4-g*term;
    return disc>=0?Math.atan(term/(distance*(v*v+Math.sqrt(disc)))):Math.atan2(height-p.ry,distance);
  };
  const yaw=Math.atan2(p.tx-p.rx,range),referencePitch=horizontal(p.ty,77,17.19);
  const yawOffset=p.yaw*Math.PI/180-yaw,pitchOffset=p.pitch*Math.PI/180-referencePitch;
  return {...p,tx:x,ty:y,yaw:(Math.atan2(x-p.rx,range)+yawOffset)*180/Math.PI,
    pitch:(horizontal(y,p.speed)+pitchOffset)*180/Math.PI,aimTarget:[x,y,Number.isFinite(p.targetZ)?p.targetZ:0],aimOffset:[yawOffset,pitchOffset]};
}
function prepare(p){
  let yaw=p.yaw*Math.PI/180,pitch=p.pitch*Math.PI/180;const speed=p.speed/3.6;
  const distance=Number.isFinite(p.distance)?p.distance:17.19;
  const initialState={position:[p.rx,p.ry,distance+1.25-p.extension],
    velocity:[speed*Math.sin(yaw)*Math.cos(pitch),speed*Math.sin(pitch),-speed*Math.cos(yaw)*Math.cos(pitch)]};
  const targetZ=Number.isFinite(p.targetZ)?p.targetZ:0;
  if(p.aimTarget){
    [yaw,pitch]=BallPhysics.solveAim(p,{...initialState,q:BallPhysics.initial(p)},p.aimTarget,[yaw,pitch],p.aimOffset||[0,0]);
    initialState.velocity=[speed*Math.sin(yaw)*Math.cos(pitch),speed*Math.sin(pitch),-speed*Math.cos(yaw)*Math.cos(pitch)];
  }
  const flight=BallPhysics.simulate(p,[yaw,pitch],.002,true,targetZ-8,initialState,targetZ);
  return {p:{...p,yaw:yaw*180/Math.PI,pitch:pitch*180/Math.PI},xyz:Float64Array.from(flight.samples.flatMap(s=>s.p)),dt:flight.dt,
    end:flight.end.t,arrival:flight.home.t,contact:flight.home.p};
}
function position(f,t){
  t=Math.max(0,Math.min(f.end,t));
  const i=Math.min(f.xyz.length/3-2,Math.floor(t/f.dt));
  const k=(t-i*f.dt)/(Math.min(f.end,(i+1)*f.dt)-i*f.dt);
  return [0,1,2].map(j=>f.xyz[i*3+j]*(1-k)+f.xyz[i*3+3+j]*k);
}
function receive(f,pose,skill=.72){
 const dx=f.contact[0]-pose.x,dy=f.contact[1]-pose.y;
 const co=Math.cos(pose.roll),si=Math.sin(pose.roll);
 const u=dx*co-dy*si,v=dx*si+dy*co;
 const facing=BallPhysics.dot(pose.normal,f.incoming);
 const padding=BallPhysics.R*.9;
 const pocket=facing>.45&&(u/(.072+padding))**2+(v/(.081*pose.open+padding))**2<=1;
 const wrist=((u+.018)/(.065+padding))**2+((v+.098)/(.045+padding))**2<=1;
 const edge=(u/(.113+padding))**2+(v/(.15+padding))**2<=1;
 if(!edge)return {zone:'miss',label:'글러브 밖'};
 if(!pocket&&!wrist)return {zone:'edge',label:'테두리에 맞고 흘렀어요'};
 const grip=Math.min(.95,(1-skill)*.26+Math.abs(pose.x-pose.body)*.32+(wrist?.30:0));
 return {zone:wrist?'wrist':'pocket',label:wrist?'손목 충격':pose.scooping?'스쿱 포구':'포켓 캐치',grip,transfer:260+grip*580,fumble:grip>.35};
}
function aiFieldingPlan(f,reactionMs=320){
  const flightTime=f?.arrival;
  if(!Number.isFinite(flightTime)||!Array.isArray(f.contact)||f.contact.length<2||!f.contact.every(Number.isFinite))return {caught:false,response:0,bodyX:0,jump:0,crouch:0};
  const response=Math.max(0,flightTime-reactionMs/1000);
  const reachX=Math.min(.62,.03+response*2.4);
  const reachY=Math.min(.66,.03+response*2);
  const caught=flightTime>reactionMs/1000&&(f.contact[0]/reachX)**2+((f.contact[1]-1.42)/reachY)**2<=1;
  const run=Math.min(.62,response*2.4);
  const bodyX=Math.max(-run,Math.min(run,-f.contact[0]));
  const jump=Math.min(.62,Math.max(0,f.contact[1]-1.82))*Math.min(1,response/.35);
  const crouch=Math.min(.34,Math.max(0,1.05-f.contact[1])*.48)*Math.min(1,response/.22);
  return {caught,response,bodyX,jump,crouch};
}
function aiReceives(f,reactionMs=320){
  return aiFieldingPlan(f,reactionMs).caught;
}
