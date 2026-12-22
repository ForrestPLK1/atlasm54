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
def write_mesh(body,liners):
  vertices=[]; normals=[]; triangles=[]; mats=[]
  for k,shape in enumerate([body]+list(liners)):
    log(f'tessellating solid {k}')
    BRepMesh_IncrementalMesh(shape.wrapped,.025,False,.055,True)
    for i,f in enumerate(shape.Faces()):
      if i%500==0: log(f'face {i}')
      loc=TopLoc_Location();t=BRep_Tool.Triangulation_s(f.wrapped,loc)
      if not t or not t.NbTriangles():continue
      off=len(vertices)//3
      center=f.Center();typ=f.geomType();mat=3 if k else 12
      if not k and typ=='PLANE':
        n=f.normalAt()
        if (abs(n.y)>.99 and (abs(center.y-210)<.12 or abs(center.y+47)<.12 or abs(center.y)<.12)
            or abs(n.z)>.99 and (abs(center.z-293)<.12 or abs(center.z+293)<.12)
            or abs(n.x)>.99 and (abs(center.x-106)<.12 or abs(center.x-84)<.12 and abs(center.y-143)<18
                                or abs(center.x+88)<.12 and abs(center.y-95)<14)):
          mat=0
      if not k and typ=='CYLINDER':
        a=BRepAdaptor_Surface(f.wrapped).Cylinder()
        if abs(a.Radius()-32.5)<1e-5 and abs(a.Axis().Direction().Z())>.99:mat=0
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
  qxyz=np.rint(xyz*100).astype('<i2')
  assert np.max(np.abs(qxyz.astype(np.float32)/100-xyz))<=.0051
  qnorm=np.rint(np.clip(norm,-1,1)*32767).astype('<i2')
  def b64(arr):return base64.b64encode(arr.tobytes()).decode('ascii')
  data={'format':'atlas-cad-v1','units':'mm','positionScale':.01,'normalScale':1/32767,'vertexCount':len(xyz)//3,'triangleCount':len(material),'linearDeflection':.025,'angularDeflection':.055,'xyz':b64(qxyz),'normal':b64(qnorm),'tri':b64(idx),'mat':b64(material)}
  (OUT/'block-cad-mesh.js').write_text('/* Generated from valid OCCT B-rep. */\nglobalThis.ATLAS_CAD_BLOCK='+json.dumps(data,separators=(',',':'))+';\n',encoding='utf-8')
  log(f'PASS {data["vertexCount"]} vertices, {data["triangleCount"]} triangles')
if __name__=='__main__':
  shapes=cq.importers.importStep(str(OUT/'M54B30-block.step')).val().Solids()
  assert len(shapes)==7
  shapes.sort(key=lambda s:s.Volume(),reverse=True)
  log('STEP import: seven solids')
  write_mesh(shapes[0],shapes[1:])
