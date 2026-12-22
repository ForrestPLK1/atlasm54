/* Generated OCCT mesh, lossless compressed integer geometry. */
globalThis.ATLAS_INTAKE_READY=(async()=>{
 try {
 const meta={"format":"atlas-cad-v1","units":"mm","positionScale":0.01,"positionOrigin":[222.36000061035156,157.47000122070312,0.0],"normalScale":3.051850947599719e-05,"vertexCount":454065,"triangleCount":838324,"linearDeflection":0.025,"angularDeflection":0.085};
 const compressed=atob(globalThis.ATLAS_INTAKE_CHUNKS.join(""));
 delete globalThis.ATLAS_INTAKE_CHUNKS;
 const bytes=new Uint8Array(compressed.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=compressed.charCodeAt(i);
 const buf=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const n=meta.vertexCount*3,t=meta.triangleCount;
 if(buf.byteLength!==n*4+t*13)throw Error('CAD data size');
 const xyz=new Int16Array(buf,0,n),normal=new Int16Array(buf,n*2,n),tri=new Uint32Array(buf,n*4,t*3),mat=new Uint8Array(buf,n*4+t*12,t);
 for(let i=3;i<n;i++){xyz[i]+=xyz[i-3];normal[i]+=normal[i-3]}
 for(let i=1;i<tri.length;i++)tri[i]+=tri[i-1];
 globalThis.ATLAS_CAD_INTAKE={...meta,xyz,normal,tri,mat};
 }catch(e){console.warn('AtlasM54: CAD mesh unavailable',e)}
})();
