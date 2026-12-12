// Chromium can warp the pointer to the origin during a lock request, even
// before pointerlockchange. Match that displacement, not a delay or speed.
const lockMotion=(()=>{
 let last=null, request=null, restore=null;
 const point=e=>[Math.trunc(e.clientX),Math.trunc(e.clientY)];
 function note(e){
  if(e.pointerType!=='mouse'||document.pointerLockElement)return;
  last=point(e);
  if(e.type!=='pointermove')restore=null;
 }
 for(const type of ['pointerdown','pointerup','pointermove'])window.addEventListener(type,note,true);
 document.addEventListener('pointerlockchange',()=>{
  if(!document.pointerLockElement)request=null;
 });
 function begin(){restore=null;request=last}
 function failed(){request=restore=null}
 function delta(e){
  const dx=e.movementX||0,dy=e.movementY||0;
  if(e.pointerType!=='mouse'||(!dx&&!dy))return [dx,dy];
  const [x,y]=point(e);
  if(request){
   const [a,b]=request;request=null;
   if(dx===-a&&dy===-b&&((x===0&&y===0)||
      (document.pointerLockElement===canvas&&x===a&&y===b))){
    restore=[a,b];last=restore;return [0,0];
   }
  }
  // Only compensate a matching origin-based first event on unlock.
  // Locked relative motion always passes through after the transition.
  if(restore&&!document.pointerLockElement){
   const [a,b]=restore;restore=null;
   if(dx===x&&dy===y)return [x-a,y-b];
  }
  return [dx,dy];
 }
 return {begin,failed,delta};
})();
