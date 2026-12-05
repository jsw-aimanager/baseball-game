/* GPU rendering and pose/size LOD. Rendering never updates physical state. */
(function(root){
  'use strict';
  const cpu=root.BallRenderer,P=root.BallPhysics,contexts=new WeakMap(),profiles=new Map();
  const vertex=`attribute vec3 position;attribute vec3 color;uniform vec4 pose;uniform mat3 view;uniform vec3 center;uniform vec2 viewport;uniform float focal;uniform float scale;uniform bool perspective;uniform float fillLight;varying vec3 tint;varying vec3 worldNormal;varying float detail;
  vec3 rotateQ(vec3 v){return v+2.0*cross(pose.xyz,cross(pose.xyz,v)+pose.w*v);}
  void main(){vec3 point=view*rotateQ(position);vec3 n=normalize(view*rotateQ(normalize(position)));float light=fillLight+(1.0-fillLight)*max(0.0,dot(n,normalize(vec3(-.3,.4,-.86))));tint=color*light;worldNormal=rotateQ(normalize(position));detail=color.r<.9?1.0:0.0;
  if(perspective){point+=center;float near=.01;float far=100.0;gl_Position=vec4(2.0*focal*point.x/viewport.x,2.0*focal*point.y/viewport.y,(far+near)/(far-near)*point.z-2.0*far*near/(far-near),point.z);}
  else{gl_Position=vec4(2.0*scale*point.x/viewport.x,2.0*scale*point.y/viewport.y,point.z/${P.R*2},1.0);}}`;
  const fragment=`precision mediump float;varying vec3 tint;varying vec3 worldNormal;varying float detail;uniform sampler2D profile;uniform vec3 spinAxis;uniform float bandBlend;
  void main(){float latitude=dot(normalize(worldNormal),spinAxis);float density=texture2D(profile,vec2((latitude+1.0)*.5,.5)).r;vec3 shade=mix(tint,vec3(.72,.16,.11),bandBlend*density*(1.0-detail));gl_FragColor=vec4(shade,detail>.5?1.0-bandBlend:1.0);}`;
  function bandProfile(p){
    const key=JSON.stringify([p.preset,p.axis,p.gyro]);if(profiles.has(key))return profiles.get(key);
    const q=P.initial({...p,phase:0}),axis=P.rotate([-q[0],-q[1],-q[2],q[3]],P.unit(P.spin({...p,rpm:60}))),bins=new Float64Array(64);
    const count=2048,width=.0012;
    for(let i=0;i<count;i++){
      const t=(i+.5)*2*Math.PI/count,n=P.seamPoint(t),next=P.seamPoint(t+2*Math.PI/count),arc=P.length(P.add(next,P.scale(n,-1)))*P.R;
      const center=(P.dot(n,axis)+1)*.5*63;
      for(let j=Math.max(0,Math.floor(center)-4);j<=Math.min(63,Math.ceil(center)+4);j++)bins[j]+=arc*width*Math.exp(-.5*((j-center)/1.2)**2)/(Math.sqrt(2*Math.PI)*1.2)/(4*Math.PI*P.R*P.R/64);
    }
    const data=new Uint8Array(64*4);for(let i=0;i<64;i++){data[i*4]=Math.round(Math.min(.25,bins[i])*255);data[i*4+3]=255;}
    const value={key,data};profiles.set(key,value);return value;
  }
  function appearance(p,diameter,displayInterval,rate,paused,mode='auto'){
    if(!p||paused||rate<.5||p.rpm===0||mode==='detail'||diameter<12)return 0;
    if(mode==='bands')return 1;
    const turn=p.rpm*2*Math.PI/60*Math.max(0,Math.min(displayInterval,.05))*rate;
    const x=Math.max(0,Math.min(1,(turn-.45)/(Math.PI/2-.45))),size=Math.max(0,Math.min(1,(diameter-12)/12));
    return x*x*(3-2*x)*size;
  }
  function sphere(rows,columns){
    const faces=[],point=(a,b)=>[P.R*Math.cos(a)*Math.cos(b),P.R*Math.sin(a),P.R*Math.cos(a)*Math.sin(b)];
    for(let i=0;i<rows;i++)for(let j=0;j<columns;j++){
      const a=-Math.PI/2+i*Math.PI/rows,b=j*2*Math.PI/columns;
      const v=[point(a,b),point(a+Math.PI/rows,b),point(a+Math.PI/rows,b+2*Math.PI/columns),point(a,b+2*Math.PI/columns)];
      faces.push({vertices:[v[0],v[1],v[2]],color:[248,246,236]},{vertices:[v[0],v[2],v[3]],color:[248,246,236]});
    }
    return faces;
  }
  const body=sphere(32,64),low=sphere(10,20);
  const high=[...body,...cpu.geometry.map(face=>{
    let vertices=face.color[0]===105?face.vertices.map(p=>P.scale(P.unit(p),P.R+.000025)):face.vertices;
    if(face.color[0]!==83)vertices=[vertices[0],vertices[2],vertices[1]];
    return {...face,vertices};
  })];
  function compile(gl,type,source){const shader=gl.createShader(type);gl.shaderSource(shader,source);gl.compileShader(shader);if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));return shader;}
  function upload(gl,faces){
    const values=[];for(const face of faces)for(const p of face.vertices)values.push(...p,...face.color.map(c=>c/255));
    const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(values),gl.STATIC_DRAW);
    return {buffer,count:faces.length*3};
  }
  function context(canvas){
    if(contexts.has(canvas))return contexts.get(canvas);
    const gl=canvas.getContext('webgl',{alpha:true,antialias:false,powerPreference:'high-performance'});
    if(!gl){const state={backend:'CPU fallback',ctx:canvas.getContext('2d')};contexts.set(canvas,state);return state;}
    try{
      const program=gl.createProgram();gl.attachShader(program,compile(gl,gl.VERTEX_SHADER,vertex));gl.attachShader(program,compile(gl,gl.FRAGMENT_SHADER,fragment));gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
      const state={gl,program,high:upload(gl,high),body:upload(gl,body),low:upload(gl,low),backend:'WebGL',key:null};
      state.position=gl.getAttribLocation(program,'position');state.color=gl.getAttribLocation(program,'color');state.uniforms={};for(const name of ['pose','view','center','viewport','focal','scale','perspective','fillLight','profile','spinAxis','bandBlend'])state.uniforms[name]=gl.getUniformLocation(program,name);
      state.texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,state.texture);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,64,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(256));
      gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.enable(gl.CULL_FACE);gl.frontFace(gl.CW);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);contexts.set(canvas,state);return state;
    }catch(error){const state={backend:'WebGL error',error:error.message,gl};contexts.set(canvas,state);return state;}
  }
  function size(canvas){const dpr=Math.min(devicePixelRatio||1,2),w=canvas.clientWidth,h=canvas.clientHeight;if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);}return {w,h,dpr};}
  function clear(canvas){const state=contexts.get(canvas);if(!state)return;state.key=null;if(state.gl){state.gl.clearColor(0,0,0,0);state.gl.clear(state.gl.COLOR_BUFFER_BIT|state.gl.DEPTH_BUFFER_BIT);}else state.ctx.clearRect(0,0,canvas.width,canvas.height);}
  function draw(canvas,q,view,options){
    const {w,h,dpr}=size(canvas),state=context(canvas);
    const perspective=!!options.center,center=options.center||[0,0,0],focal=options.focal||1;
    const optical=perspective?cpu.optics(center,focal):null;
    if(perspective&&!optical){clear(canvas);return {backend:state.backend};}
    const pixels=perspective?optical.centerDiameter:2*P.R*options.scale;
    const bandBlend=appearance(options.p,pixels,options.interval||0,options.rate||1,options.paused,options.mode);
    const profile=options.p?bandProfile(options.p):null;
    const key=JSON.stringify([q,center,w,h,options.focal,options.scale,bandBlend,profile?.key,view([1,0,0]),view([0,1,0]),view([0,0,1])]);
    if(state.key===key)return {backend:state.backend,cached:true,lod:pixels<12?'body':bandBlend>.999?'rotation-bands':bandBlend>0?'blend':'seam',bandBlend};
    state.key=key;
    if(!state.gl){const ctx=state.ctx;ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);cpu.ball(ctx,q,w/2,h/2,options.scale||focal/center[2],view,perspective?{...options,width:w,height:h}:null);return {backend:state.backend};}
    if(state.error)return {backend:state.backend,error:state.error};
    const gl=state.gl,u=state.uniforms,mesh=pixels<12?state.low:bandBlend>.999?state.body:state.high;
    const basis=[view([1,0,0]),view([0,1,0]),view([0,0,1])];gl.frontFace(P.dot(basis[0],P.cross(basis[1],basis[2]))<0?gl.CCW:gl.CW);
    gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.useProgram(state.program);gl.bindBuffer(gl.ARRAY_BUFFER,mesh.buffer);
    gl.enableVertexAttribArray(state.position);gl.vertexAttribPointer(state.position,3,gl.FLOAT,false,24,0);gl.enableVertexAttribArray(state.color);gl.vertexAttribPointer(state.color,3,gl.FLOAT,false,24,12);
    if(profile&&state.profileKey!==profile.key){gl.bindTexture(gl.TEXTURE_2D,state.texture);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,64,1,0,gl.RGBA,gl.UNSIGNED_BYTE,profile.data);state.profileKey=profile.key;}
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,state.texture);gl.uniform1i(u.profile,0);gl.uniform1f(u.bandBlend,bandBlend);gl.uniform3fv(u.spinAxis,options.p?P.unit(P.spin(options.p)):[1,0,0]);
    gl.uniform1f(u.fillLight,.72+.22*Math.max(0,Math.min(1,(6-pixels)/4)));gl.uniform4fv(u.pose,q);gl.uniformMatrix3fv(u.view,false,[...view([1,0,0]),...view([0,1,0]),...view([0,0,1])]);gl.uniform3fv(u.center,center);gl.uniform2f(u.viewport,w,h);gl.uniform1f(u.focal,focal);gl.uniform1f(u.scale,options.scale||1);gl.uniform1i(u.perspective,perspective);gl.drawArrays(gl.TRIANGLES,0,mesh.count);
    return {backend:state.backend,lod:pixels<12?'body':bandBlend>.999?'rotation-bands':bandBlend>0?'blend':'seam',bandBlend};
  }
  function backendInfo(canvas){const state=contexts.get(canvas);if(!state?.gl)return state?.backend;const extension=state.gl.getExtension('WEBGL_debug_renderer_info');return extension?state.gl.getParameter(extension.UNMASKED_RENDERER_WEBGL):state.gl.getParameter(state.gl.RENDERER);}
  root.BallRenderer={...cpu,draw,clear,backendInfo,bandProfile,appearance};
})(window);
