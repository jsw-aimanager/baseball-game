import {readFileSync} from 'node:fs';
import {strict as assert} from 'node:assert';
import {runInNewContext} from 'node:vm';
const canvas={},listeners={};
const document={pointerLockElement:null,addEventListener:(k,f)=>listeners[k]=f};
const guard=runInNewContext(readFileSync(new URL('pointer.js',import.meta.url),'utf8')+'\nlockMotion',{window:document,document,canvas});
function mouse(type,x,y,dx=0,dy=0){
 const e={type,clientX:x,clientY:y,movementX:dx,movementY:dy,pointerType:'mouse'};
 listeners[type](e);
 if(type==='pointermove')return [...guard.delta(e)];
}
const move=(...args)=>mouse('pointermove',...args);
function lock(on){document.pointerLockElement=on?canvas:null;listeners.pointerlockchange()}
for(const early of [true,false]){
 mouse('pointerup',232.5,201.4);guard.begin();
 if(!early)lock(true);
 assert.deepEqual(move(early?0:232,early?0:201,-232,-201),[0,0]);
 if(early)lock(true);
 assert.deepEqual(move(232,201,1,-2),[1,-2]);
 assert.deepEqual(move(232,201,-232,-201),[-232,-201]);
 lock(false);
 assert.deepEqual(move(254,206,254,206),[22,5]);
 assert.deepEqual(move(255,207,1,1),[1,1]);
}
mouse('pointerdown',220,110);guard.begin();lock(true);
assert.deepEqual(move(220,110,-135,216),[-135,216]);
lock(false);
assert.deepEqual(move(218,114,-2,4),[-2,4]);
guard.begin();guard.failed();
assert.deepEqual(move(0,0,-218,-114),[-218,-114]);
console.log('PASS early/late warp, relative motion, normal unlock, failed lock');
