"""Pack the generated CAD mesh for file:// and WebGL2; no network needed."""
from pathlib import Path
import base64,gzip,json
import numpy as np
OUT=Path(__file__).resolve().parents[1]/'assets'
def pack(src=OUT/'block-cad-mesh.js',dst=OUT/'block-cad-packed.js'):
    d=json.loads(src.read_text().split('ATLAS_CAD_BLOCK=')[1].strip().rstrip(';'))
    def delta(k,typ,stride):
        a=np.frombuffer(base64.b64decode(d.pop(k)),dtype=typ).copy()
        a[stride:]-=a[:-stride].copy()
        return a.tobytes()
    data=delta('xyz','<i2',3)+delta('normal','<i2',3)+delta('tri','<u4',1)+base64.b64decode(d.pop('mat'))
    z=base64.b64encode(gzip.compress(data,9,mtime=0)).decode()
    dst.write_text('''/* Generated OCCT mesh, lossless compressed integer geometry. */
globalThis.ATLAS_CAD_READY=(async()=>{
 try {
 const meta='''+json.dumps(d,separators=(',',':'))+''';
 const compressed=atob("'''+z+'''");
 const bytes=new Uint8Array(compressed.length);
 for(let i=0;i<bytes.length;i++)bytes[i]=compressed.charCodeAt(i);
 const buf=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const n=meta.vertexCount*3,t=meta.triangleCount;
 if(buf.byteLength!==n*4+t*13)throw Error('CAD data size');
 const xyz=new Int16Array(buf,0,n),normal=new Int16Array(buf,n*2,n),tri=new Uint32Array(buf,n*4,t*3),mat=new Uint8Array(buf,n*4+t*12,t);
 for(let i=3;i<n;i++){xyz[i]+=xyz[i-3];normal[i]+=normal[i-3]}
 for(let i=1;i<tri.length;i++)tri[i]+=tri[i-1];
 globalThis.ATLAS_CAD_BLOCK={...meta,xyz,normal,tri,mat};
 }catch(e){console.warn('AtlasM54: CAD mesh unavailable',e)}
})();
''')
    print(f'Packed CAD asset: {len(data):,} -> {dst.stat().st_size:,} bytes')
if __name__=='__main__':pack()
