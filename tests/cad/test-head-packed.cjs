const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
process.chdir(path.resolve(__dirname,'../..'));
(async()=>{
 const original=JSON.parse(fs.readFileSync('assets/head-cad-mesh.js','utf8').split('ATLAS_CAD_BLOCK=')[1].trim().replace(/;$/,''));
 for(const f of fs.readdirSync('assets').filter(x=>x.startsWith('head-cad-data-')).sort())new Function(fs.readFileSync('assets/'+f,'utf8'))();
new Function(fs.readFileSync('assets/head-cad-packed.js','utf8'))();await globalThis.ATLAS_HEAD_READY;
 const packed=globalThis.ATLAS_CAD_HEAD;assert.ok(packed);
 for(const key of ['xyz','normal','tri','mat'])assert.deepEqual(Buffer.from(packed[key].buffer,packed[key].byteOffset,packed[key].byteLength),Buffer.from(original[key],'base64'),key);
 for(const key of ['format','units','vertexCount','triangleCount','linearDeflection','angularDeflection','positionScale','normalScale','positionOrigin'])assert.deepEqual(packed[key],original[key],key);
 console.log('PASS lossless head geometry',packed.vertexCount,packed.triangleCount);
})().catch(err=>{console.error(err);process.exit(1)});
