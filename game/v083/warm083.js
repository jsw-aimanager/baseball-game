
// Upload skinned meshes and compile the game materials once before play.
// No time, ownership or joint state is advanced by this off-screen draw.
const warmStart083=performance.now();
{
 const target=new T.WebGLRenderTarget(32,18);
 const nodes=[player.root,partner.root,ballMesh,arms];
 const prior=nodes.map(o=>o.visible);
 const savedTarget=renderer.getRenderTarget();
 try{
  for(const node of nodes)node.visible=true;
  const probe=camera.clone();probe.position.set(3,2,4);probe.lookAt(0,1,-5);probe.layers.enable(1);
  renderer.setRenderTarget(target);renderer.render(scene6,probe);
 }finally{
  renderer.setRenderTarget(savedTarget);target.dispose();
  nodes.forEach((o,i)=>o.visible=prior[i]);
 }
}
stats083.warmupMs=performance.now()-warmStart083;