import csv,json
with open('snapshot.csv') as f:
    points=[[int(r['pair']),round(float(r['cross_sin']),4),*[round(float(r[k]),3) for k in ('x_mm','y_mm','z_mm')]] for r in csv.DictReader(f)]
assert len(points)==768
print("""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>박리선 비교</title>
<style>body{background:#0a2030;color:white;font:16px system-ui;max-width:760px;margin:auto;padding:20px}select{color:inherit;background:#194559;padding:8px;border-radius:7px}svg{width:100%;display:block}section{display:grid;grid-template-columns:1fr 1fr;text-align:center}small{color:#b2d2df}input{width:50%;vertical-align:middle}b{color:#ffbf69}</style>
<h2>투심과 포심의 3차원 박리선</h2>
<small>모델 출력 · 150 km/h · 1100 RPM · 96방위 · 공의 진행 방향 −z</small>
<p>위상 <select><option>0.25°</option><option>90.25°</option><option>180.25°</option><option>270.25°</option></select>　시점 <input aria-label="시점" type=range min="-180" max="180" value="50"></p>
<section><div>투심<svg viewBox="0 0 300 300"></svg></div><div>포심<svg viewBox="0 0 300 300"></svg></div></section>
<p>청록색 선은 박리 위치 추정값이고 <b>주황색 점</b>은 추적한 실밥이 있는 곳이다. 흐린 선은 공 뒤쪽이다.</p>
방위 <input aria-label="방위" type=range min=0 max=95 value=0> <output></output>
<p id="data"></p>
<small>흰 점이 선택한 방위다. 교차각은 표면을 기준으로 실과 상대 유동이 이루는 예각이다. CFD 실측 위상과 정합하지 않았다.</small>
<script>
const pts="""+json.dumps(points,separators=(',',':'))+""";
const [view,az]=document.querySelectorAll('input'),s=document.querySelector('select');
function draw(){
 const a=view.value*Math.PI/180,C=Math.cos(a),S=Math.sin(a);
 document.querySelector('output').textContent=az.value*3.75+'°';
 let text='';
 document.querySelectorAll('svg').forEach((svg,j)=>{
  let k=96*(4*j+s.selectedIndex);
  const r=pts.slice(k,k+96).map(([id,w,x,y,z])=>[150+3.5*(C*x+S*z),150-3.5*y,C*z-S*x,id,w]);
  let h='<circle cx="150" cy="150" r="128.1" fill="#1b394b" stroke="#416778"/>';
  r.forEach(([x,y,z,id,w],i)=>{
   const [X,Y]=r[(i+1)%96];
   h+='<g opacity="'+(z<0?.32:1)+'"><line x1="'+x+'" y1="'+y+'" x2="'+X+'" y2="'+Y+'" stroke="#57ebe0" stroke-width="2"/>';
   if(id)h+='<circle cx="'+x+'" cy="'+y+'" r="2.7" fill="#ffbf69"/>';
   h+='</g>';
  });
  const [x,y,z,id,w]=r[+az.value];
  svg.innerHTML=h+'<circle cx="'+x+'" cy="'+y+'" r="4" fill="white"/>';
  text+=(j?'포심':'투심')+'　'+(id?'#'+id+' · '+(Math.asin(w)*180/Math.PI).toFixed(1)+'°':'추적 실밥 없음')+'　'+pts[k+(+az.value)].slice(2).join(', ')+' mm<br>';
 });
 document.querySelector('#data').innerHTML=text;
}
s.onchange=view.oninput=az.oninput=draw;draw();
</script></html>""")
