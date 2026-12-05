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
function pitchConditions(session,index,windOn=true,lowToss=true){
  const seed=(session+index)>>>0;
  const p=release(seed);
  p.ground=true;
  if(lowToss&&index%4===3)p.pitch-=index%8===3?4.4:5.55; // occasional low partner toss
  function signedHash(key){
    let x=Math.imul(key^(key>>>16),0x21f0aaad);
    x=Math.imul(x^(x>>>15),0x735a2d97);
    return ((x^(x>>>15))>>>0)/2147483648-1;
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
function prepare(p){
  const yaw=p.yaw*Math.PI/180,pitch=p.pitch*Math.PI/180,speed=p.speed/3.6;
  const distance=Number.isFinite(p.distance)?p.distance:17.19;
  const initialState={position:[p.rx,p.ry,distance+1.25-p.extension],
    velocity:[speed*Math.sin(yaw)*Math.cos(pitch),speed*Math.sin(pitch),-speed*Math.cos(yaw)*Math.cos(pitch)]};
  const flight=BallPhysics.simulate(p,[yaw,pitch],.002,true,-1.11,initialState);
  return {p,xyz:Float64Array.from(flight.samples.flatMap(s=>s.p)),dt:flight.dt,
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
 const pocket=facing>.45&&(u/.072)**2+(v/(.081*pose.open))**2<=1;
 const wrist=((u+.018)/.065)**2+((v+.098)/.045)**2<=1;
 const edge=(u/.113)**2+(v/.15)**2<=1;
 if(!edge)return {zone:'miss',label:'글러브 밖'};
 if(!pocket&&!wrist)return {zone:'edge',label:'테두리에 맞고 흘렀어요'};
 const grip=Math.min(.95,(1-skill)*.26+Math.abs(pose.x-pose.body)*.32+(wrist?.30:0));
 return {zone:wrist?'wrist':'pocket',label:wrist?'손목 충격':pose.scooping?'스쿱 포구':'포켓 캐치',grip,transfer:260+grip*580,fumble:grip>.35};
}
function aiReceives(f,reactionMs=320){
  const flightTime=Number.isFinite(f.arrival)?f.arrival:f.end?.t;
  if(!Number.isFinite(flightTime)||flightTime<=reactionMs/1000)return false;
  const response=flightTime-reactionMs/1000;
  const reachX=Math.min(.62,.03+response*2.4);
  const reachY=Math.min(.66,.03+response*2);
  return (f.contact[0]/reachX)**2+((f.contact[1]-1.42)/reachY)**2<=1;
}
