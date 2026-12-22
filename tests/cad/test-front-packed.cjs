const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
process.chdir(path.resolve(__dirname,'../..'));
(async()=>{
 for(const key of ['head','timing','intake','uszcz','lancuch','vanos','disa','przep','guma','icv','maf','airbox','wkladpow','klapafil','kanal']){
  const original=JSON.parse(fs.readFileSync('assets/'+key+'-cad-mesh.js','utf8').split('ATLAS_CAD_BLOCK=')[1].trim().replace(/;$/,''));
  const manifest=fs.readFileSync('index.html','utf8');
  for(const f of fs.readdirSync('assets').filter(x=>x.startsWith(key+'-cad-data-')&&manifest.includes('assets/'+x)).sort())new Function(fs.readFileSync('assets/'+f,'utf8'))();
  new Function(fs.readFileSync('assets/'+key+'-cad-packed.js','utf8'))();
  await globalThis['ATLAS_'+key.toUpperCase()+'_READY'];
  const packed=globalThis['ATLAS_CAD_'+key.toUpperCase()];assert.ok(packed);
  for(const k of ['xyz','normal','tri','mat'])assert.deepEqual(Buffer.from(packed[k].buffer,packed[k].byteOffset,packed[k].byteLength),Buffer.from(original[k],'base64'),k);
  for(const k of ['format','units','vertexCount','triangleCount','linearDeflection','angularDeflection','positionScale','normalScale','positionOrigin'])assert.deepEqual(packed[k],original[k],k);
  console.log('PASS lossless '+key+' geometry',packed.vertexCount,packed.triangleCount);
 }
})().catch(err=>{console.error(err);process.exit(1)});
