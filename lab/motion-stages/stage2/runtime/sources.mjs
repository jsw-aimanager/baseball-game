import {makeLibrary} from './runtime.mjs';
export function createLibrary(data,joints,continuous=false){
 const l=makeLibrary(data,joints);
 if(continuous){
   const chain=l.continuous;
   // Use adjacent exact samples for stop-idle-start-forward in a single capture.
   // 6735+173=6908, 6735+237=6972; not animation generated from equations.
   l.stop=chain.slice(0,174);l.start=chain.slice(173,238);l.walk=chain.slice(237);
 }
 return l;
}
