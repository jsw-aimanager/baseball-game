// One valid G grants exactly one partner release; movement/gaze never revoke it.
window.CatchReady = (() => {
 const defaults={key:'KeyG',gestureMs:700};
 function create(options={}){
  const config={...defaults,...options};let required=true,permit=false,signalAt=-Infinity,reason='start',serial=0;
  return {config,reset(){required=true;permit=false;signalAt=-Infinity;reason='start';serial=0},
   require(why){required=true;reason=why},consume(){permit=false;required=true;reason='next-throw'},resume(){},
   signal(eligible,now){if(!eligible||permit)return false;permit=true;required=false;reason='acknowledged';signalAt=now;serial++;return true},
   get allowed(){return permit},get snapshot(){return {required,permit,reason,signalAt:Number.isFinite(signalAt)?signalAt:null,serial}},
   gesture(now){const age=now-signalAt;if(age<0||age>=config.gestureMs)return 0;const u=age/config.gestureMs;return u<.3?Math.sin(u/.3*Math.PI/2):u<.5?1:Math.cos((u-.5)/.5*Math.PI/2)}
  };
 }
 return {defaults,create};
})();
