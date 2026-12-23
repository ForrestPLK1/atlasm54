/* Generated OCCT mesh, lossless compressed integer geometry. */
globalThis.ATLAS_SKORUPA_READY=(async()=>{
 try {
 const meta={"format":"atlas-cad-v1","units":"mm","positionScale":0.1,"positionOrigin":[80.66999816894531,245.36000061035156,-1422.5],"normalScale":3.051850947599719e-05,"vertexCount":478972,"triangleCount":729634,"linearDeflection":0.22,"angularDeflection":0.11};
 const compressed=atob(globalThis.ATLAS_SKORUPA_CHUNKS.join(""));
 delete globalThis.ATLAS_SKORUPA_CHUNKS;
 const bytes=new Uint8Array(compressed.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=compressed.charCodeAt(i);
 const buf=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const n=meta.vertexCount*3,t=meta.triangleCount;
 if(buf.byteLength!==n*4+t*13)throw Error('CAD data size');
 const xyz=new Int16Array(buf,0,n),normal=new Int16Array(buf,n*2,n),tri=new Uint32Array(buf,n*4,t*3),mat=new Uint8Array(buf,n*4+t*12,t);
 for(let i=3;i<n;i++){xyz[i]+=xyz[i-3];normal[i]+=normal[i-3]}
 for(let i=1;i<tri.length;i++)tri[i]+=tri[i-1];
 globalThis.ATLAS_CAD_SKORUPA={...meta,xyz,normal,tri,mat};
 }catch(e){console.warn('AtlasM54: CAD mesh unavailable',e)}
})();
