"""Generate the atlas mesh directly from the STEP, using OCCT UV surface normals."""
from pathlib import Path
import math,time,base64,json
import cadquery as cq
import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepLProp import BRepLProp_SLProps
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED
from OCP.BRepMesh import BRepMesh_IncrementalMesh
OUT=Path(__file__).resolve().parents[1]/'assets'
t0=time.monotonic()
def log(s):print(f'{time.monotonic()-t0:.1f}s {s}',flush=True)
def write_mesh(shapes,target):
  linear,angular=(.015,.085) if target=="head" else ((.015,.065) if target=="timing" else ((.025,.085) if target=="intake" else (.045,.12)))
  # The entire E46 shell exceeds the ±327.67 mm range of the engine codec.
  # Keep int16 and vary the position step per asset. Normals stay unchanged.
  if target=="skorupa":linear,angular=.22,.11
  scale=10 if target=="skorupa" else 50 if target=="belka" else 100
  vertices=[]; normals=[]; triangles=[]; mats=[]
  for k,(_,shape,base_mat) in enumerate(shapes):
    
    if k%20==0:log(f"tessellating solid {k}")
    insert_mat=5
    BRepMesh_IncrementalMesh(shape.wrapped,linear,False,angular,True)
    for i,f in enumerate(shape.Faces()):
      if i%500==0: log(f'face {i}')
      loc=TopLoc_Location();t=BRep_Tool.Triangulation_s(f.wrapped,loc)
      if not t or not t.NbTriangles():continue
      off=len(vertices)//3
      center=f.Center();typ=f.geomType();mat=base_mat
      if not k and target in ['timing','head'] and typ=='PLANE':
        n=f.normalAt()
        if target=='timing' and abs(n.z)>.99 and (abs(center.z-293)<.15 or abs(center.z-335)<.15):mat=0
        if target=='head' and (abs(n.y)>.99 and (abs(center.y-214)<.1 or abs(center.y-317)<.1) or abs(n.x)>.99 and abs(abs(center.x)-98)<.15 or abs(n.z)>.99 and abs(abs(center.z)-288)<.15):mat=0
      sign=-1 if f.wrapped.Orientation()==TopAbs_REVERSED else 1
      tr=loc.Transformation();adapt=BRepAdaptor_Surface(f.wrapped)
      props=BRepLProp_SLProps(adapt,1,1e-8)
      for j in range(1,t.NbNodes()+1):
        p=t.Node(j).Transformed(tr);vertices.extend((p.X(),p.Y(),p.Z()))
        try:
          uv=t.UVNode(j);props.SetParameters(uv.X(),uv.Y());v=props.Normal()
          normals.extend((sign*v.X(),sign*v.Y(),sign*v.Z()))
        except Exception:
          v=f.normalAt(cq.Vector(p.X(),p.Y(),p.Z()));normals.extend(v.toTuple())
      for j in range(1,t.NbTriangles()+1):
        a,b,c=t.Triangle(j).Get()
        if sign==-1:b,c=c,b
        triangles.extend((off+a-1,off+b-1,off+c-1));mats.append(mat)
  xyz=np.asarray(vertices,dtype='<f4');norm=np.asarray(normals,dtype='<f4');idx=np.asarray(triangles,dtype='<u4');material=np.asarray(mats,dtype='u1')
  assert len(xyz)==len(norm) and len(idx)==3*len(material) and idx.max()<len(xyz)//3
  assert np.isfinite(xyz).all() and np.isfinite(norm).all()
  # Store a per-asset origin so large positive assembly coordinates cannot
  # overflow a signed 16-bit mesh.
  points=xyz.reshape(-1,3)
  origin=np.round((points.min(axis=0)+points.max(axis=0))/2,2)
  q=np.rint((points-origin)*scale)
  assert q.min()>=-32768 and q.max()<=32767
  qxyz=q.astype('<i2').reshape(-1)
  assert np.max(np.abs(qxyz.reshape(-1,3).astype(np.float32)/scale+origin-points))<=.51/scale
  qnorm=np.rint(np.clip(norm,-1,1)*32767).astype('<i2')
  def b64(arr):return base64.b64encode(arr.tobytes()).decode('ascii')
  data={'format':'atlas-cad-v1','units':'mm','positionScale':1/scale,'positionOrigin':origin.astype(float).tolist(),'normalScale':1/32767,'vertexCount':len(xyz)//3,'triangleCount':len(material),'linearDeflection':linear,'angularDeflection':angular,'xyz':b64(qxyz),'normal':b64(qnorm),'tri':b64(idx),'mat':b64(material)}
  (OUT/f'{target}-cad-mesh.js').write_text('/* Generated from valid OCCT B-rep. */\nglobalThis.ATLAS_CAD_BLOCK='+json.dumps(data,separators=(',',':'))+';\n',encoding='utf-8')
  log(f'PASS {data["vertexCount"]} vertices, {data["triangleCount"]} triangles')
def make_asset(target,shapes):
    import re,math
    from pack_mesh import pack
    write_mesh(shapes,target)
    out=OUT/f'{target}-cad-packed.js'
    pack(OUT/f'{target}-cad-mesh.js',out)
    source=out.read_text().replace('ATLAS_CAD_READY',f'ATLAS_{target.upper()}_READY').replace('ATLAS_CAD_BLOCK',f'ATLAS_CAD_{target.upper()}')
    m=re.search(r'const compressed=atob\("([A-Za-z0-9+/=]+)"\);',source)
    data=m.group(1); size=2000000; count=math.ceil(len(data)/size)
    chunks=f'ATLAS_{target.upper()}_CHUNKS'
    # Small assets use one script instead of separate chunks.
    if len(data)<1900000:
        out.write_text(source)
    else:
        for i in range(count):
            (OUT/f'{target}-cad-data-{i}.js').write_text(f'globalThis.{chunks} ??= [];\nglobalThis.{chunks}[{i}]="{data[i*size:(i+1)*size]}";\n')
        source=source[:m.start()]+f'const compressed=atob(globalThis.{chunks}.join(""));\n delete globalThis.{chunks};'+source[m.end():]
        out.write_text(source)
    log(f'{target}: {count} chunks')
if __name__=='__main__':
    import sys
    for target in sys.argv[1:]:
        shapes=cq.importers.importStep(str(OUT/f'M54B30-{target}.step')).val().Solids()
        assert all(s.isValid() for s in shapes)
        shapes.sort(key=lambda s:s.Volume(),reverse=True)
        if target=='head':
            assert len(shapes)==49
            shaped=[('head',shapes[0],12)]+[('insert',x,3 if x.BoundingBox().zlen>20 else 6) for x in shapes[1:]]
        elif target=='timing':
            assert len(shapes)==2
            shaped=[('casting',shapes[0],12),('seal',shapes[1],5)]
        else:
            shaped=[(target,x,4) for x in shapes]
        make_asset(target,shaped)
