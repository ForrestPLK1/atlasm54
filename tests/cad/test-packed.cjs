const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
process.chdir(path.resolve(__dirname,'../..'));
(async()=>{
 const original=JSON.parse(fs.readFileSync('assets/block-cad-mesh.js','utf8').split('ATLAS_CAD_BLOCK=')[1].trim().replace(/;$/,''));
 new Function(fs.readFileSync('assets/block-cad-packed.js','utf8'))();
 await globalThis.ATLAS_CAD_READY;
 const packed=globalThis.ATLAS_CAD_BLOCK;
 assert.ok(packed);
 for(const key of ['xyz','normal','tri','mat']){
  const actual=Buffer.from(packed[key].buffer,packed[key].byteOffset,packed[key].byteLength);
  assert.deepEqual(actual,Buffer.from(original[key],'base64'),key);
 }
 for(const key of ['format','units','vertexCount','triangleCount','linearDeflection','angularDeflection','positionScale','normalScale'])assert.equal(packed[key],original[key],key);
 console.log('PASS lossless packed geometry:',packed.vertexCount,packed.triangleCount);
})().catch(err=>{console.error(err);process.exit(1)});
