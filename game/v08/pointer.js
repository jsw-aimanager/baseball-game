// Chromium can warp the pointer to the origin during a lock request, even
// before pointerlockchange. Match that displacement, not a delay or speed.
const lockMotion=(()=>{
 let last=null, request=null, restore=null, buttonEcho=false;
 let previous=null, echo=null;
 const point=e=>[Math.trunc(e.clientX),Math.trunc(e.clientY)];
 function note(e){
  if(e.pointerType!=='mouse')return;
  if(document.pointerLockElement){
   if(e.type!=='pointermove')buttonEcho=!!echo && document.pointerLockElement===canvas;
   return;
  }
  buttonEcho=false;
  last=point(e);
  if(e.type!=='pointermove')restore=null;
 }
 for(const type of ['pointerdown','pointerup','pointermove'])window.addEventListener(type,note,true);
 document.addEventListener('pointerlockchange',()=>{
  if(!document.pointerLockElement){request=previous=echo=null;buttonEcho=false;}
 });
 function begin(){buttonEcho=false;restore=previous=echo=null;request=last}
 function failed(){buttonEcho=false;request=restore=previous=echo=null}
 function delta(e){
  const dx=e.movementX||0,dy=e.movementY||0;
  if(e.pointerType!=='mouse')return [dx,dy];
  const afterButton=buttonEcho;
  buttonEcho=false;
  if(!dx&&!dy)return [0,0];
  const [x,y]=point(e);
  if(request){
   const [a,b]=request;request=null;
   if(dx===-a&&dy===-b&&((x===0&&y===0)||
      (document.pointerLockElement===canvas&&x===a&&y===b))){
    restore=[a,b];echo=[dx,dy];last=restore;return [0,0];
   }
  }
  // A frozen pointer can echo the origin warp after a button edge.
  // After an exact out-and-back pair the same echo can repeat the return
  // vector. Both actual moves still pass through, even if they cancel out.
  if(restore && document.pointerLockElement===canvas){
   const [a,b]=restore;
   if((x===0&&y===0)||(x===a&&y===b)){
    if(afterButton && echo && dx===echo[0] && dy===echo[1])return [0,0];
    // Require the inferred absolute point to be closer to the observed
    // lock position than the origin. Small real reversals must survive.
    if(previous && previous[0]===-dx && previous[1]===-dy && dx<0 && dy<0
       && Math.hypot(dx+a,dy+b)<Math.hypot(dx,dy))
     echo=[dx,dy];
    else echo=[-a,-b];
    previous=[dx,dy];
   }else previous=echo=null;
  }
  // Only compensate a matching origin-based first event on unlock.
  if(restore&&!document.pointerLockElement){
   const [a,b]=restore;restore=null;
   if(dx===x&&dy===y)return [x-a,y-b];
  }
  return [dx,dy];
 }
 return {begin,failed,delta};
})();
