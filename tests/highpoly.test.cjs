'use strict';
// Run from repository root: node tests/highpoly.test.cjs [--full]
// --full includes the 3+ million-triangle head refinement (may take a minute).
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {Worker}=require('node:worker_threads');
const html=fs.readFileSync(process.env.ATLAS_INDEX||path.join(__dirname,'..','index.html'),'utf8');
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
new Function(script);
const app=new Function("return "+script.slice(0,script.indexOf("const root=document")).trimStart()+`
 return {pieces,byKey,state,hp,raster,headHighWorkerSource,getPixels:()=>pixels};})();`)();
assert.equal(app.pieces.length,111);
new Function(app.headHighWorkerSource);
const wrapper=`
const {parentPort}=require('node:worker_threads');
globalThis.onmessage=null;globalThis.postMessage=(data,transfer)=>parentPort.postMessage(data,transfer);
`+app.headHighWorkerSource+`\nparentPort.on('message', data=>onmessage({data}));`;
function generate(key){return new Promise((resolve,reject)=>{
 const worker=new Worker(wrapper,{eval:true});
 let previous=0;
 worker.on('error',err=>{worker.terminate();reject(err)});
 worker.on('message',message=>{
  try{
   assert.equal(message.key,key);
   if(message.type==='progress'){assert.ok(message.progress>=previous&&message.progress<=1);previous=message.progress;return}
   worker.terminate();
   if(message.type==='error')reject(Error(message.message));else resolve(message);
  }catch(err){worker.terminate();reject(err)}
 });
 worker.postMessage({key});
})}
function render(key,mesh){
 Object.assign(app.state,{view:'dev',sel:key,solo:true,zoom:4.5,px:0,py:0,labels:false,lock:false,yaw:45,pitch:-38,explode:0,persp:false});
 Object.assign(app.hp,{enabled:true,key,mesh});
 app.raster(640,420,false,true);
 assert.ok(app.getPixels().some((x,i)=>i%4===3&&x>0),'Empty high-poly render');
 app.raster(320,210,true,true);
 assert.ok(app.getPixels().some((x,i)=>i%4===3&&x>0),'Empty drag-LOD render');
 app.hp.mesh=null;app.hp.enabled=false;
}
(async()=>{
 for(const key of (process.argv.includes('--full')?['glowica','loze_dolot','loze_wydech']:['loze_dolot','loze_wydech'])){
  const t=Date.now(),mesh=await generate(key),normal=app.byKey[key];
  assert.ok(mesh.mat.length>normal.mat.length*3);
  assert.equal(mesh.tri.length,mesh.mat.length*3);assert.equal(mesh.normal.length,mesh.xyz.length);assert.equal(mesh.vertexMat.length,mesh.xyz.length/3);
  assert.ok(mesh.xyz.every(Number.isFinite));assert.ok(mesh.normal.every(Number.isFinite));assert.ok(mesh.tri.every(i=>i<mesh.xyz.length/3));
  assert.ok(mesh.mat.every(m=>[0,3,6].includes(m)));
  render(key,mesh);
  console.log(key,normal.mat.length,'→',mesh.mat.length,'triangles in',Date.now()-t,'ms');
 }
 console.log('PASS');
})().catch(err=>{console.error(err);process.exit(1)});
