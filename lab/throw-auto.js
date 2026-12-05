/* Automatic throw plan: one sample of release variables, never a sampled landing point. */
(function(root){
'use strict';const P=root.BallPhysics,T=root.ThrowPhysics,H=root.HumanPitch;
function widths(skill,rpm){if(!Number.isFinite(skill)||skill<0||skill>100)throw Error('제구 숙련은 0~100입니다.');const k=1-skill/100;return {speedPercent:5*k,rpm:Math.min(165,rpm*.25)*k,yawDeg:3*k,pitchDeg:2.5*k,positionM:.03*k,axisDeg:4*k,gyroDeg:3*k,phaseDeg:6*k};}
function plan(p,aim,power,skill,seed,sequence,startMs){
 if(typeof seed!=='string'||!seed.trim()||seed.length>64||!Number.isSafeInteger(sequence)||sequence<1||!Number.isFinite(startMs))throw Error('송구 시드/순번 입력 오류');
 const nominal=T.release(p,aim,power,startMs+120,startMs+330),w=widths(skill,p.rpm),noise=key=>H.triangular(H.random('throw-auto-02:'+seed,sequence,key));
 const error={speedPercent:noise('speed')*w.speedPercent,rpm:noise('rpm')*w.rpm,yawDeg:noise('yaw')*w.yawDeg,pitchDeg:noise('pitch')*w.pitchDeg,positionM:['x','y','z'].map(k=>noise('position-'+k)*w.positionM),axisDeg:noise('axis')*w.axisDeg,gyroDeg:noise('gyro')*w.gyroDeg,phaseDeg:noise('phase')*w.phaseDeg};
 const yaw=aim.yaw+error.yawDeg*Math.PI/180,pitch=aim.pitch+error.pitchDeg*Math.PI/180,speed=P.length(nominal.initial.v)*(1+error.speedPercent/100);
 const velocity=P.scale([Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),-Math.cos(yaw)*Math.cos(pitch)],speed);
 const params={...nominal.params,rpm:p.rpm+error.rpm,axis:nominal.params.axis+error.axisDeg,gyro:nominal.params.gyro+error.gyroDeg,speed:speed*3.6,phase:((p.phase+error.phaseDeg)%360+360)%360};
 const omega=P.spin(params),n=P.length(omega);if(n){params.axis=Math.atan2(omega[1],omega[0])*180/Math.PI;params.gyro=Math.asin(Math.max(-1,Math.min(1,omega[2]/n)))*180/Math.PI;}
 const initial={...nominal.initial,p:P.add(nominal.initial.p,error.positionM),v:velocity,q:P.advance(nominal.initial.q,P.scale(n?P.unit(omega):T.rotate([1,0,0],aim),error.phaseDeg*Math.PI/180),1)};
 return {...nominal,startMs,sequence,seed,skill,nominalSpeedKmh:P.length(nominal.initial.v)*3.6,widths:w,error,params,angularVelocity:omega,initial};
}
root.ThrowAuto={plan,widths};
})(typeof window==='undefined'?globalThis:window);
