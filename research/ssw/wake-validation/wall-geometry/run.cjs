// Run the existing solver through the final field, replacing only its reporting tail.
const fs=require('node:fs'),path=require('node:path');
const base=fs.readFileSync(path.join(__dirname,'../curved-wall/audit.cjs'),'utf8');
const pieces=base.split('const t0=box');
if(pieces.length!==2)throw Error('check audit.cjs version');
const report=fs.readFileSync(path.join(__dirname,'geometry.js'),'utf8');
new Function('require','process',pieces[0]+report)(require,process);
