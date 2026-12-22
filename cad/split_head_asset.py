"""Keep file:// compatible packed CAD data in three manageable Git blobs."""
from pathlib import Path
import math,re
OUT=Path(__file__).resolve().parents[1]/'assets'
def split(out=OUT/'head-cad-packed.js'):
    s=out.read_text()
    m=re.search(r'const compressed=atob\("([A-Za-z0-9+/=]+)"\);',s)
    if not m:raise ValueError('Expected unsplit packed CAD source')
    base64=m.group(1); size=4*math.ceil(len(base64)/12)
    for i in range(3):
        data=base64[i*size:(i+1)*size]
        (OUT/f'head-cad-data-{i}.js').write_text(f'globalThis.ATLAS_HEAD_CHUNKS ??= [];\nglobalThis.ATLAS_HEAD_CHUNKS[{i}]="{data}";\n')
    s=s[:m.start()]+'const compressed=atob(globalThis.ATLAS_HEAD_CHUNKS.join(""));\n delete globalThis.ATLAS_HEAD_CHUNKS;'+s[m.end():]
    out.write_text(s)
if __name__=='__main__':split()
