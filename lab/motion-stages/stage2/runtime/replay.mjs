import fs from 'node:fs';
import assert from 'node:assert/strict';
import {runner} from './runtime.mjs';
import {createLibrary} from './sources.mjs';
const data=JSON.parse(fs.readFileSync(new URL('../suite-v6-legacy.json',import.meta.url)));
const body=JSON.parse(fs.readFileSync(new URL('../../stage1/neutral.json',import.meta.url)));
for(const [key,file] of [['turnLeft','left-turn'],['turnRight','right-turn']])data[key]=JSON.parse(fs.readFileSync(new URL('./'+file+'.json',import.meta.url)));
data.continuous=JSON.parse(fs.readFileSync(new URL('./continuous.json',import.meta.url)));
const lib=createLibrary(data,body.joints,process.argv.includes('--continuous')), rad=x=>x*Math.PI/180;
function run({mirrored=false,reverse=false,release=198}={}){
 const r=runner(lib,process.argv.includes('--continuous')), trace=[];
 for(let i=0;i<520;i++){
  const input={forward:i>=12&&i<release,look:rad((i<35||i>=62&&i<release?0:i<62?19:reverse&&i>=release+4?0:92)*(mirrored?-1:1))};
  trace.push(r.step(input));
 }
 return trace;
}
const a=run(), b=run({reverse:true}), mirrored=run({mirrored:true}), short=run({release:54});
assert.deepEqual(a.slice(0,202),b.slice(0,202),'same input prefix must give exact same pose');
assert.equal(a[61].accepted,0);
assert.equal(b.at(-1).accepted,0);
assert.equal(a.at(-1).accepted,1);
assert.equal(mirrored.at(-1).accepted,1);
assert.ok(short.some(f=>f.phase==='stop'));
assert.ok(a.some(f=>f.phase==='walk'));
const summarize=trace=>({maxDriftMm:Math.max(...trace.map(f=>f.drift))*1000,
 maxRootFrameMm:Math.max(...trace.map(f=>f.moved))*1000,
 transitions:trace.flatMap(f=>f.transition?[f.transition]:[])});
const evidence={prefixTicks:202,held:summarize(a),reversed:summarize(b),mirrored:summarize(mirrored),releasedEarly:summarize(short)};
console.log(JSON.stringify(evidence,null,2));
