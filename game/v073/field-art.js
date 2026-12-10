// Static artwork at the existing playable bounds. These meshes do not participate in collisions.
function fieldTexture(width, height, paint) {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  paint(canvas.getContext('2d'), width, height);
  const texture = new T.CanvasTexture(canvas);
  texture.colorSpace = T.SRGBColorSpace;
  texture.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  return texture;
}
function fieldSurface(size, position, color, map = null) {
  const mesh = new T.Mesh(
    new T.BoxGeometry(...size),
    new T.MeshStandardMaterial({color, map, roughness: .96})
  );
  mesh.position.set(...position);
  mesh.receiveShadow = true;
  scene6.add(mesh);
}
function repeatableFieldRandom() {
  let seed = 707;
  return () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}
const turf = fieldTexture(512, 1024, (g, width, height) => {
  const clay = 24;
  g.fillStyle = '#88624b';
  g.fillRect(0, 0, width, height);
  for (let y = clay; y < height - clay; y += 52) {
    g.fillStyle = Math.floor((y-clay)/52)%2 ? '#364e36' : '#455e3c';
    g.fillRect(clay,y,width-2*clay,Math.min(52,height-clay-y));
  }
  const random=repeatableFieldRandom();
  for (let i=0;i<32000;i++) {
    const x=random()*width, y=random()*height;
    const grass=x>clay&&x<width-clay&&y>clay&&y<height-clay;
    g.fillStyle=random()<.5?(grass?'#1f352761':'#53382762'):(grass?'#8a9b6656':'#c69c7755');
    g.fillRect(x,y,1.2,grass?1+random()*2:1.2);
  }
  // Turf-to-clay edge is decorative. The walls are the visible physical boundary.
  g.strokeStyle='#b7a783a0';
  g.lineWidth=1.4;
  g.strokeRect(clay+.5,clay+.5,width-2*clay-1,height-2*clay-1);
});
fieldSurface([24,.3,48],[0,-.15,-8],0xffffff,turf);
function wallFinish(widthMetres) {
  return fieldTexture(1024,256,(g,width,height)=>{
    // The lower panels stay dark behind the white ball at normal release heights.
    g.fillStyle='#182638';g.fillRect(0,0,width,height);
    g.fillStyle='#283847';g.fillRect(0,0,width,78);
    g.fillStyle='#425263';g.fillRect(0,77,width,3);
    g.fillStyle='#31413f';g.fillRect(0,156,width,100);
    g.fillStyle='#9a8058';g.fillRect(0,155,width,2);
    for(let i=0;i<widthMetres;i+=1.5){
      const x=Math.round(i/widthMetres*width);
      g.fillStyle='#142629';g.fillRect(x,158,2,98);
      g.fillStyle='#3e504c';g.fillRect(x+2,158,1,98);
    }
    for(let i=0;i<widthMetres;i+=3){
      const x=Math.round(i/widthMetres*width);
      g.fillStyle='#182635';g.fillRect(x+8,15,Math.round(width/widthMetres*2.35),25);
      g.fillStyle='#60707a';g.fillRect(x+8,15,Math.round(width/widthMetres*2.35),2);
      g.fillStyle='#334657';g.fillRect(x+8,22,Math.round(width/widthMetres*2.35),1);
    }
  });
}
const sideFinish=wallFinish(48), endFinish=wallFinish(24);
for(const x of [-12,12])fieldSurface([.3,8,48],[x,4,-8],0xffffff,sideFinish);
for(const z of [-32,16])fieldSurface([24,8,.3],[0,4,z],0xffffff,endFinish);
fieldSurface([24,.20,48],[0,8.10,-8],0x304354);
