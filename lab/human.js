/* Seeded, bounded pitch plans and a three-pitch background queue. No render/physics time RNG. */
(function(root){
  'use strict';
  function check(seed,spread,sequence){
    if(typeof seed!=='string'||!seed.trim()||seed.length>64)throw Error('시드는 1~64자의 문자열이어야 합니다.');
    if(!Number.isFinite(spread)||spread<0||spread>5)throw Error('변동 폭은 0~5% 범위여야 합니다.');
    if(!Number.isSafeInteger(sequence)||sequence<1||sequence>1e9)throw Error('투구 순번 범위 오류');
  }
  function random(seed,sequence,channel){
    let h=2166136261;const key=seed+'\u0000'+sequence+'\u0000'+channel;
    for(let i=0;i<key.length;i++)h=Math.imul(h^key.charCodeAt(i),16777619);
    h=Math.imul(h^(h>>>16),0x7feb352d);h=Math.imul(h^(h>>>15),0x846ca68b);
    return ((h^(h>>>16))>>>0)/4294967295;
  }
  function triangular(u){return u<.5?Math.sqrt(2*u)-1:1-Math.sqrt(2*(1-u));}
  function bounded(base,spread,u){
    if(!Number.isFinite(base)||base<0||!Number.isFinite(spread)||spread<0||spread>5||!Number.isFinite(u)||u<0||u>1)throw Error('변동 입력 오류');
    return Math.max(base*(1-spread/100),Math.min(base*(1+spread/100),base*(1+triangular(u)*spread/100)));
  }
  function accuracySettings(a={major:.52,minor:.27,angle:90,gain:0}){
    for(const [key,min,max] of [['major',.01,1],['minor',.01,1],['angle',-180,180],['gain',0,100]])if(!Number.isFinite(a[key])||a[key]<min||a[key]>max)throw Error('제구 입력 범위 오류 · '+key);
    if(a.minor>a.major)throw Error('반단축은 반장축보다 클 수 없습니다.');return {...a};
  }
  function standard(seed,sequence){
    const u=random(seed,sequence,'landing-radius'),theta=2*Math.PI*random(seed,sequence,'landing-angle');
    const radius=Math.sqrt(-2*Math.log(1-.9*u))/Math.sqrt(-2*Math.log(.1));
    return {x:radius*Math.cos(theta),y:radius*Math.sin(theta),radius};
  }
  function landing(standard,a){
    a=accuracySettings(a);if(a.gain===100)return {x:0,y:0};const scale=(100-a.gain)/100,c=Math.cos(a.angle*Math.PI/180),s=Math.sin(a.angle*Math.PI/180),x=a.major*standard.x*scale,y=a.minor*standard.y*scale;
    return {x:c*x-s*y,y:s*x+c*y};
  }
  function plan(p,seed,spread,sequence,accuracy,rpmSpread=165){
    check(seed,spread,sequence);
    if(!Number.isFinite(rpmSpread)||rpmSpread<0||rpmSpread>500)throw Error('RPM 편차는 0~500RPM이어야 합니다.');
    const speedU=random(seed,sequence,'speed'),rpmU=random(seed,sequence,'rpm'),effectiveRpmWidth=Math.min(rpmSpread,p.rpm*.25);
    const standardized=standard(seed,sequence),offset=accuracy?landing(standardized,accuracy):{x:0,y:0};
    return {sequence,seed,spread,rpmSpread,effectiveRpmWidth,noise:{speedU,rpmU},standardized,offset,aim:{x:p.tx,y:p.ty},nominalSpeed:p.speed,nominalRpm:p.rpm,p:{...p,tx:p.tx+offset.x,ty:p.ty+offset.y,speed:bounded(p.speed,spread,speedU),rpm:p.rpm+effectiveRpmWidth*triangular(rpmU)}};
  }
  class Queue{
    constructor(compute,onchange=()=>{}){this.compute=compute;this.onchange=onchange;this.generation=0;this.entries=[];this.next=1;this.pending=null;this.active=false;}
    clear(){this.generation++;this.active=false;this.entries=[];this.pending=null;this.started=null;this.lastReadyMs=null;this.initialReadyMs=null;this.firstReadyMs=null;this.onchange();}
    start(p,angles,seed,spread,endZ,accuracy,firstSequence=1,rpmSpread=165){
      check(seed,spread,firstSequence);if(!Number.isFinite(rpmSpread)||rpmSpread<0||rpmSpread>500)throw Error('RPM 편차 범위 오류');if(accuracy)accuracySettings(accuracy);this.clear();this.active=true;this.config={p:{...p},angles:[...angles],seed,spread,rpmSpread,endZ,accuracy:accuracy?{...accuracy}:undefined};this.next=firstSequence;this.started=performance.now();this.fill();
    }
    async fill(){
      if(!this.active||this.pending||this.entries.length>=3)return;
      const generation=this.generation,c=this.config,item=plan(c.p,c.seed,c.spread,this.next++,c.accuracy,c.rpmSpread),start=performance.now();
      this.pending=item;this.onchange();
      try{
        const result=await this.compute(item,c);
        if(generation!==this.generation||!this.active)return;
        this.entries.push({...item,result,readyMs:performance.now()-start});
      }catch(error){if(generation!==this.generation||!this.active)return;this.entries.push({...item,error:error.message,readyMs:performance.now()-start});}
      if(generation!==this.generation||!this.active)return;
      this.pending=null;this.lastReadyMs=performance.now()-start;
      if(this.firstReadyMs===null&&this.entries.some(item=>!item.error))this.firstReadyMs=performance.now()-this.started;
      if(this.entries.length===3&&this.entries.every(item=>!item.error)&&this.initialReadyMs===null)this.initialReadyMs=performance.now()-this.started;
      this.onchange();this.fill();
    }
    take(){const item=this.entries.shift()||null;if(item){this.onchange();this.fill();}return item;}
    snapshot(){return {generation:this.generation,active:this.active,next:this.next,ready:this.entries.map(({result,...item})=>({...item,homeTime:result?.home.end.t})),pending:this.pending?{...this.pending}:null,firstReadyMs:this.firstReadyMs,initialReadyMs:this.initialReadyMs,lastReadyMs:this.lastReadyMs};}
  }
  root.HumanPitch={random,triangular,bounded,plan,standard,landing,accuracySettings,Queue};
})(typeof window==='undefined'?globalThis:window);
