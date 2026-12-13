 function surface(){
  const mat=new MeshStandardMaterial({color:0xffffff,metalness:0,roughness:.69});
  const uniforms={threadMap:{value:atlas},hideMap:{value:hide},pixels:{value:240},
    turn:{value:Array.from({length:n},()=>new Quaternion())},sweep:{value:0}};
  mat.onBeforeCompile=s=>{
   Object.assign(s.uniforms,uniforms);
   s.vertexShader='varying vec3 unitBall; varying vec3 vEast;\n'+s.vertexShader.replace('#include <begin_vertex>',`
    #include <begin_vertex>
    unitBall=normal;
    vEast=normalMatrix*normalize(vec3(normal.z,0.,-normal.x)+vec3(0.,0.,1e-7));`);
   s.fragmentShader=`
   varying vec3 unitBall; varying vec3 vEast;
   uniform sampler2D threadMap,hideMap;
   uniform vec4 turn[8];
   uniform float pixels,sweep;
   vec2 coordBall(vec3 d){
     return vec2(atan(d.z,-d.x)*0.1591549431+.0,0.5+asin(clamp(d.y,-1.,1.))*0.3183098862);
   }
   vec3 rotateBall(vec4 q,vec3 x){return x+2.*cross(q.xyz,cross(q.xyz,x)+q.w*x);}
   `+s.fragmentShader;
   s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
    vec3 d=normalize(unitBall);
    vec2 uvBall=coordBall(d);
    float detail=smoothstep(6.,22.,pixels);
    float grain=smoothstep(28.,100.,pixels);
    float limb=clamp(0.5*pixels*max(length(dFdx(d)),length(dFdy(d))),1.,4.);
    float lod=max(0.,log2(489.*limb/max(1.,pixels)));
    vec4 thread=textureLod(threadMap,uvBall,lod);
    vec3 pores=textureLod(hideMap,uvBall*vec2(9.,4.),lod+.6).rgb;
    float motion=smoothstep(.001,.06,sweep);
    float red=thread.b;
    if(sweep>.001 && pixels>5.){
      float blurLod=max(lod,log2(max(1.,sweep*244.46/8.*.65)));
      float sumRed=0.;
      for(int j=0;j<8;j++){
        vec3 past=rotateBall(turn[j],d);
        sumRed+=textureLod(threadMap,coordBall(past),blurLod).b;
      }
      red=mix(red,sumRed*.125,motion);
    }
    red=mix(.042,red,smoothstep(5.,15.,pixels));
    float crisp=detail*(1.-motion*.92);
    float poreTone=(pores.b-.5)*grain*(1.-red);
    vec3 leather=vec3(.887,.844,.754)*(1.+poreTone*.23);
    vec3 cord=vec3(.444,.026,.017);
    diffuseColor.rgb=mix(leather,cord,red)*mix(1.,thread.a,crisp);
   `).replace('#include <roughnessmap_fragment>',`
    #include <roughnessmap_fragment>
    roughnessFactor=clamp(.72-.24*red-.22*poreTone,.35,.88);
   `).replace('#include <normal_fragment_maps>',`
    #include <normal_fragment_maps>
    vec3 tangentBall=normalize(vEast-normal*dot(normal,vEast)+vec3(1e-7));
    vec3 downBall=cross(tangentBall,normal);
    vec2 bump=(thread.rg-vec2(128./255.))*1.65*crisp+
      (pores.rg-.5)*.55*grain*(1.-red);
    normal=normalize(normal+tangentBall*bump.x+downBall*bump.y);
   `);
  };
  return {mat,uniforms};
 }
