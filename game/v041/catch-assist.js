// Game tuning in metres and milliseconds. Pure functions for future 3D use.
const CatchAssist={
 plan({time,pocket,ball,target,arrival,lastGazeMove,scooping}){
  const ms=arrival-time,dx=target[0]-pocket.x,dy=target[1]-pocket.y,distance=Math.hypot(dx,dy);
  if(scooping||time-lastGazeMove>450||lastGazeMove>time)return null;
  if(ball[2]-pocket.z>5||ball[2]<pocket.z||ms<85||ms>280)return null;
  if(distance>.25||Math.hypot(ball[0]-pocket.x,ball[1]-pocket.y)>.40||Math.abs(target[0]-pocket.body)>.9)return null;
  const duration=Math.max(65,distance/1.5*1000);
  return duration+35<=ms?{x:dx,y:dy,start:time+35,duration}:null;
 },
 sample(plan,time){
  if(!plan)return {x:0,y:0,speed:0};
  const u=Math.max(0,Math.min(1,(time-plan.start)/plan.duration)),k=u*u*(3-2*u);
  return {x:plan.x*k,y:plan.y*k,speed:u>0&&u<1?Math.hypot(plan.x,plan.y)*6*u*(1-u)*1000/plan.duration:0}
 }
};
