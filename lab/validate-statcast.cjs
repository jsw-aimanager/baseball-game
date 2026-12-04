/* Conditional check against a user-supplied public CSV. Does not download or calibrate data. */
const fs=require('node:fs'),crypto=require('node:crypto');
require('./physics.js');const P=BallPhysics;
if(!process.argv[2])throw Error('Usage: node lab/validate-statcast.cjs /path/to/single_game_request.csv');
function csv(text){
  const rows=[];let row=[],field='',quoted=false;
  for(let i=0;i<text.length;i++){
    const c=text[i];
    if(c==='"'){if(quoted&&text[i+1]==='"'){field+='"';i++;}else quoted=!quoted;}
    else if(c===','&&!quoted){row.push(field);field='';}
    else if(c==='\n'&&!quoted){row.push(field.replace(/\r$/,''));if(row.some(Boolean))rows.push(row);row=[];field='';}
    else field+=c;
  }
  if(field||row.length){row.push(field);rows.push(row);}
  const header=rows.shift();return rows.map(values=>Object.fromEntries(header.map((key,i)=>[key,values[i]||''])));
}
const bytes=fs.readFileSync(process.argv[2]),records=csv(bytes.toString('utf8')),results=[];
for(const row of records){
  if(row.pitch_type!=='FF'||Number(row.game_year)>2025)continue;
  const keys=['vx0','vy0','vz0','ax','ay','az','plate_x','plate_z','release_spin_rate'];
  if(keys.some(key=>row[key]===''||!Number.isFinite(Number(row[key]))))continue;
  const [vx,vy,vz,ax,ay,az,px,pz,rpm]=keys.map(key=>Number(row[key]));
  const fitTime=(-vy-Math.sqrt(vy*vy-2*ay*(50-17/12)))/ay;
  const position=[(px-vx*fitTime-.5*ax*fitTime**2)*.3048,(pz-vz*fitTime-.5*az*fitTime**2)*.3048,(50-17/12)*.3048];
  const velocity=[vx*.3048,vz*.3048,vy*.3048],speed=P.length(velocity)*3.6;
  if(!(fitTime>0&&fitTime<1&&pz>.3&&speed>=40&&speed<=180&&rpm>=0&&rpm<=5000))continue;
  const id=`${row.game_pk}/${row.at_bat_number}/${row.pitch_number}`;
  const p={speed,rpm,axis:0,gyro:0,phase:0,rx:0,ry:1.8,extension:1.5,tx:0,ty:1.2,drag:.35,seam:.08,preset:'four',seamOn:true};
  try{
    const flight=P.simulate(p,[0,0],.00025,false,0,{position,velocity});
    const fitEndSpeed=Math.hypot(vx+ax*fitTime,vy+ay*fitTime,vz+az*fitTime)*.3048*3.6;
    results.push({id,date:row.game_date,timeMs:(flight.end.t-fitTime)*1000,xCm:(flight.end.p[0]-px*.3048)*100,heightCm:(flight.end.p[1]-pz*.3048)*100,endSpeedKmh:P.length(flight.end.v)*3.6-fitEndSpeed});
  }catch(error){results.push({id,error:error.message});}
  if(results.length===20)break;
}
const valid=results.filter(row=>!row.error),stats={};
for(const key of ['timeMs','xCm','heightCm','endSpeedKmh']){
  const values=valid.map(row=>row[key]),absolute=values.map(Math.abs).sort((a,b)=>a-b);
  stats[key]={mae:absolute.reduce((a,b)=>a+b,0)/valid.length,bias:values.reduce((a,b)=>a+b,0)/valid.length,medianAbs:absolute[Math.floor(absolute.length*.5)],p95Abs:absolute[Math.min(absolute.length-1,Math.floor(absolute.length*.95))]};
}
console.log(JSON.stringify({sourceSha256:crypto.createHash('sha256').update(bytes).digest('hex'),assumptions:'Fitted 50ft v and reconstructed x/z using fitted plate target; assume transverse backspin/gyro0/phase0. Not an independent release-state measurement. No calibration.',n:valid.length,excluded:results.length-valid.length,stats,results},null,2));
