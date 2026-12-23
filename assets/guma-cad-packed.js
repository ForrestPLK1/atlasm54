/* Generated OCCT mesh, lossless compressed integer geometry. */
globalThis.ATLAS_GUMA_READY=(async()=>{
 try {
 const meta={"format":"atlas-cad-v1","units":"mm","positionScale":0.01,"positionOrigin":[362.5899963378906,59.56999969482422,50.810001373291016],"normalScale":3.051850947599719e-05,"vertexCount":101491,"triangleCount":192296,"linearDeflection":0.045,"angularDeflection":0.12};
 const compressed=atob(globalThis.ATLAS_GUMA_CHUNKS.join(""));
 delete globalThis.ATLAS_GUMA_CHUNKS;
 const bytes=new Uint8Array(compressed.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=compressed.charCodeAt(i);
 const buf=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const n=meta.vertexCount*3,t=meta.triangleCount;
 if(buf.byteLength!==n*4+t*13)throw Error('CAD data size');
 const xyz=new Int16Array(buf,0,n),normal=new Int16Array(buf,n*2,n),tri=new Uint32Array(buf,n*4,t*3),mat=new Uint8Array(buf,n*4+t*12,t);
 for(let i=3;i<n;i++){xyz[i]+=xyz[i-3];normal[i]+=normal[i-3]}
 for(let i=1;i<tri.length;i++)tri[i]+=tri[i-1];
 globalThis.ATLAS_CAD_GUMA={...meta,xyz,normal,tri,mat};
 }catch(e){console.warn('AtlasM54: CAD mesh unavailable',e)}
})();
