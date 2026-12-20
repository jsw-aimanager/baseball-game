// Transfer H29 to the shared MPFB joint hierarchy. Do not rescale the throwing chain.
export function projectPitcher(T,source,template){
 const root=new T.Group(),joints={},links=[],surfaces=[]
 root.name='MPFB • H29'
 source.frame.add(root)
 const names={Spine:'Lumbar',Spine1:'Thorax',Spine2:'Thorax',Neck:'Cervical'}
 for(const bone of template.bones){
   const name=bone.name
   if(/Hand.+|Toe/.test(name))continue
   const driver=source.bones[names[name]||name.replace('Shoulder','Scapula')]
   if(!driver)throw Error('Unknown joint '+name)
   const dest=joints[name]=new T.Bone()
   dest.name=name
   const parent=joints[bone.parent.name]||root
   parent.add(dest)
   links.push({driver,dest,mid:name==='Spine1'})
 }
 // Transfer the rigid surfaces after H29 records its LOD pairs.
 // Fingers, wrist roll, clavicle and toe keep their original auxiliary channels.
 for(const [name,node] of Object.entries(source.bones)){
   const key=({Lumbar:'Spine',Thorax:'Spine2',Cervical:'Neck'})[name]||
     name.replace(/Scapula|Clavicle/,'Shoulder').replace('Pronator','ForeArm').replace('Toe','Foot').replace(/Hand.+/,'Hand')
   const target=joints[key]
   if(!target)throw Error('Missing surface parent '+name)
   const holder=new T.Group()
   target.add(holder)
   for(const child of [...node.children])if(child.isMesh)holder.add(child)
   const aux=/Clavicle|Pronator|Toe|Hand.+/.test(name)
   surfaces.push({node,holder,aux})
 }
 const inverse=new T.Matrix4(),frame=new T.Matrix4(),scale=new T.Vector3()
 const a=new T.Vector3(),b=new T.Vector3()
 function sync(){
   source.frame.updateWorldMatrix(true,true)
   for(const {driver,dest,mid} of links){
     frame.copy(driver.matrixWorld)
     if(mid){
       a.setFromMatrixPosition(source.bones.Lumbar.matrixWorld)
       frame.setPosition(a.lerp(b.setFromMatrixPosition(frame),.5))
     }
     frame.premultiply(inverse.copy(dest.parent.matrixWorld).invert())
     frame.decompose(dest.position,dest.quaternion,scale)
     dest.updateWorldMatrix(false,false)
   }
   for(const {node,holder,aux} of surfaces){
     holder.visible=node.visible
     if(aux){
       holder.matrixAutoUpdate=false
       holder.matrix.multiplyMatrices(inverse.copy(holder.parent.matrixWorld).invert(),node.matrixWorld)
     }
     holder.updateWorldMatrix(false,true)
   }
 }
 sync()
 return {sync,joints,surfaces}
}
