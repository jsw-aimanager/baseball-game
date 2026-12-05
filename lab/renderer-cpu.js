/* v3: procedural cover, raised crossed stitches, shaded trough and paired leather shoulders.
   Dimensions are illustrative local offsets, not a measured or scanned regulation asset. */
(function(root){
  'use strict';
  const P=root.BallPhysics,{R,unit,add,scale,cross,rotate}=P;
  const faces=[];
  function tube(path,radius,closed,color){
    const rings=path.map((point,i)=>{
      const next=path[Math.min(i+1,path.length-1)],previous=path[Math.max(i-1,0)];
      const tangent=unit(add(next,scale(previous,-1))),normal=unit(point),side=unit(cross(tangent,normal));
      return Array.from({length:4},(_,j)=>add(point,scale(add(scale(normal,Math.cos(j*Math.PI/2)),scale(side,Math.sin(j*Math.PI/2))),radius)));
    });
    for(let i=0;i<rings.length-(closed?0:1);i++)for(let j=0;j<4;j++){
      const a=rings[i][j],b=rings[(i+1)%rings.length][j],c=rings[(i+1)%rings.length][(j+1)%4],d=rings[i][(j+1)%4];
      faces.push({vertices:[a,b,c],color},{vertices:[a,c,d],color});
    }
  }
  function frame(t){
    const normal=P.seamPoint(t),tangent=unit(add(P.seamPoint(t+.0001),scale(P.seamPoint(t-.0001),-1))),side=unit(cross(normal,tangent));
    return {normal,tangent,side};
  }
  function surface(t,across,height){const f=frame(t);return scale(unit(add(f.normal,scale(f.side,across/R))),R+height);}
  const count=192;
  // A dark trough and two leather lips replace the continuous red wire in v2.
  tube(Array.from({length:count},(_,i)=>surface(i*2*Math.PI/count,0,-.00028)),.00050,true,[105,76,52]);
  for(const sign of [-1,1])tube(Array.from({length:count},(_,i)=>surface(i*2*Math.PI/count,sign*.00072,.00018)),.00028,true,[225,211,180]);
  const stitchCount=108,spacing=2*Math.PI/stitchCount;
  for(let i=0;i<stitchCount;i++){
    const t=(i+.5)*spacing;
    // Two diagonal, arched thread runs bridge opposite leather edges.
    for(const sign of [-1,1]){
      const path=Array.from({length:5},(_,j)=>{
        const u=j/4,across=(2*u-1)*.0022;
        const along=t+sign*(u-.5)*spacing*.65;
        const height=-.00008+.00057*Math.sin(Math.PI*u);
        return surface(along,across,height);
      });
      tube(path,.00030,false,sign===1?[177,36,27]:[194,44,30]);
    }
    // Punctures on both panels, placed where the thread enters the leather.
    for(const sign of [-1,1]){
      const f=frame(t+spacing*.325),center=surface(t+spacing*.325,sign*.0022,.00004);
      const ring=Array.from({length:8},(_,j)=>add(center,add(scale(f.tangent,.00038*Math.cos(j*2*Math.PI/8)),scale(f.side,.00025*Math.sin(j*2*Math.PI/8)))));
      const color=[83,63,43];
      for(let j=0;j<ring.length;j++)faces.push({vertices:[center,ring[j],ring[(j+1)%ring.length]],color});
    }
  }
  function dot(a,b){return a.reduce((s,n,i)=>s+n*b[i],0);}
  function optics(center,focal){
    const d=P.length(center);
    if(d<=R+.005||center[2]<=R+.005)return null;
    return {distance:d,angle:2*Math.asin(R/d),centerDiameter:2*focal*R/Math.sqrt(d*d-R*R)};
  }
  function ball(ctx,q,cx,cy,pixelsPerMeter,view,options){
    const transform=view||((v)=>v);
    const center=options?.center,focal=options?.focal;
    const optical=center?optics(center,focal):null;
    if(center&&!optical)return;
    const project=v=>center?[options.width/2+(center[0]+v[0])*focal/(center[2]+v[2]),options.height/2-(center[1]+v[1])*focal/(center[2]+v[2])]:[cx+v[0]*pixelsPerMeter,cy-v[1]*pixelsPerMeter];
    const outline=[];
    if(center){
      const direction=unit(center),reference=Math.abs(direction[1])>.9?[1,0,0]:[0,1,0];
      const u=unit(cross(direction,reference)),v=cross(direction,u),circleCenter=scale(center,-R*R/(optical.distance*optical.distance)),circleRadius=R*Math.sqrt(1-R*R/(optical.distance*optical.distance));
      for(let i=0;i<=80;i++)outline.push(project(add(circleCenter,scale(add(scale(u,Math.cos(i*2*Math.PI/80)),scale(v,Math.sin(i*2*Math.PI/80))),circleRadius))));
    }else for(let i=0;i<=80;i++)outline.push([cx+R*pixelsPerMeter*Math.cos(i*2*Math.PI/80),cy+R*pixelsPerMeter*Math.sin(i*2*Math.PI/80)]);
    const xs=outline.map(p=>p[0]),ys=outline.map(p=>p[1]),left=Math.min(...xs),right=Math.max(...xs),top=Math.min(...ys),bottom=Math.max(...ys),radius=(right-left)/2;
    const gradient=ctx.createRadialGradient((left+right)/2-radius*.3,(top+bottom)/2-radius*.3,Math.max(.0001,radius*.03),(left+right)/2,(top+bottom)/2,Math.max(.001,radius));
    gradient.addColorStop(0,'#fffef7');gradient.addColorStop(.75,'#f3f0e5');gradient.addColorStop(1,'#b9b8ad');
    ctx.fillStyle=gradient;ctx.beginPath();outline.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.fill();
    const eyeDirection=center?unit(center):[0,0,1],horizon=center?-R/optical.distance:0;
    if(radius<3)return {width:right-left,height:bottom-top,optical};
    const vertexCache=new Map();
    const transformedVertex=v=>{if(!vertexCache.has(v))vertexCache.set(v,transform(rotate(q,v)));return vertexCache.get(v);};
    const transformed=faces.map(face=>{
      const vertices=face.vertices.map(transformedVertex),mid=scale(vertices.reduce(add,[0,0,0]),1/3),radial=unit(mid);
      if(dot(radial,eyeDirection)>horizon+.018)return null;
      if(center&&vertices.some(v=>center[2]+v[2]<.02))return null;
      const light=.48+.52*Math.max(0,-radial[0]*.3+radial[1]*.4-radial[2]*.86);
      return {vertices,depth:mid[2],color:face.color.map(c=>Math.round(c*light))};
    }).filter(Boolean).sort((a,b)=>b.depth-a.depth);
    for(const face of transformed){ctx.fillStyle=`rgb(${face.color.join(',')})`;ctx.beginPath();face.vertices.forEach((v,i)=>{const p=project(v);if(i)ctx.lineTo(...p);else ctx.moveTo(...p);});ctx.closePath();ctx.fill();}
    return {width:right-left,height:bottom-top,optical};
  }
  root.BallRenderer={ball,optics,triangleCount:faces.length,geometry:faces};
})(window);
