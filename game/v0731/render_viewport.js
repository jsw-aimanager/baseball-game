// Inserted into the standalone module. Input/physics ownership is untouched.
// Cache CSS viewport and FOV values, not canvas backing pixels (which depend on DPR).
let viewportWidth, viewportHeight, viewportFov;
function updateProjectionForViewport(){
 const w=innerWidth,h=innerHeight,f=Number(fov.value);
 if(w<=0||h<=0)return;
 const sizeChanged=w!==viewportWidth||h!==viewportHeight;
 if(sizeChanged)renderer.setSize(w,h,false);
 if(sizeChanged||f!==viewportFov){
  camera.aspect=w/h;camera.fov=f;camera.updateProjectionMatrix();
  viewportWidth=w;viewportHeight=h;viewportFov=f;
 }
}
