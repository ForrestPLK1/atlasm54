"""Geometric acceptance checks for the reconstruction, not OEM metrology.

B-rep Boolean tests check continuous volumes, rather than a rendered
silhouette or thousands of slow point classifications.
"""
import json, math, time
from pathlib import Path
import cadquery as cq
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN,TopAbs_ON
from OCP.gp import gp_Pnt

def cyl(axis,lo,hi,u,v,r):
    p={'Y':(u,lo,v),'X':(lo,u,v),'Z':(u,v,lo)}[axis]
    d={'Y':(0,1,0),'X':(1,0,0),'Z':(0,0,1)}[axis]
    return cq.Solid.makeCylinder(r,hi-lo,cq.Vector(*p),cq.Vector(*d))
def ann(axis,lo,hi,u,v,r,R):
    return cyl(axis,lo,hi,u,v,R).cut(cyl(axis,lo-.1,hi+.1,u,v,r))
def volume(s):return sum(x.Volume() for x in s.Solids())
def valid(s):return s.isValid() and len(s.Solids())==1

def validate_block(body,liners,centres,mains,head_bottom,head_rows,drain,pump,filter_bolts):
    assert valid(body) and len(liners)==6 and all(valid(s) for s in liners)
    print('Validating continuous B-rep volumes',flush=True)
    results={}
    failures=[]
    tables={}
    start=time.monotonic()
    def group(name,probes,want_metal):
        # The probes in each group are mutually disjoint. A single Common
        # operation with the compound prevents repeated B-rep classifier setup.
        shape=cq.Compound.makeCompound([x[1] for x in probes])
        exp=sum(volume(x[1]) for x in probes)
        intersection=body.intersect(shape,tol=1e-6)
        act=volume(intersection)
        missing=max(0,exp-act) if want_metal else act
        print(f'{time.monotonic()-start:.1f}s {name}: residual {missing:.8f} mm3 (probe {exp:.3f})',flush=True)
        tables[name]={'probe_mm3':exp,'unwanted_mm3':missing,'expected':'metal' if want_metal else 'void'}
        if missing>0.08:
            failures.append((name,missing))
            residual=shape.cut(body,tol=1e-6) if want_metal else intersection
            for solid in residual.Solids():
                if solid.Volume()>.05:
                    b=solid.BoundingBox()
                    print(f'  DEFECT {solid.Volume():.5f} mm3 bbox ({b.xmin:.2f},{b.ymin:.2f},{b.zmin:.2f}) to ({b.xmax:.2f},{b.ymax:.2f},{b.zmax:.2f})',flush=True)
    group('dry liner continuous backing',[(z,ann('Y',71.7,209.2,0,z,44.08,44.52)) for z in centres],True)
    group('dry liner fit',[(z,s) for z,s in zip(centres,liners)],False)
    group('full cylinder bores',[(z,cyl('Y',72,209,0,z,41.98)) for z in centres],False)
    centres_h=[(x,z) for z in mains for x in head_rows]
    group('14 blind head bolt cores',[(p,cyl('Y',head_bottom+.1,209,p[0],p[1],3.95)) for p in centres_h],False)
    group('14 head bolt surrounding metal',[(p,ann('Y',head_bottom+.1,207,p[0],p[1],4.7,5.55)) for p in centres_h],True)
    group('14 blind hole bottoms',[(p,cyl('Y',head_bottom-4,head_bottom-3.1,p[0],p[1],1.2)) for p in centres_h],True)
    group('seven main journal bores',[(z,cyl('Z',z-8,z+8,0,0,32.45)) for z in mains],False)
    # Upper bearing saddle only, not the separate cap.
    upper=cq.Solid.makeBox(100,50,600,cq.Vector(-50,.6,-300))
    group('seven upper bearing lands',[(z,ann('Z',z-7,z+7,0,0,33,34).intersect(upper)) for z in mains],True)
    y,z=drain;px,py=pump
    group('external feature openings',[
        ('coolant drain',cyl('X',-87,-55,y,z,5.9)),
        ('knock sensor 1',cyl('X',81,83.8,143,-136,4)),
        ('knock sensor 2',cyl('X',81,83.8,143,136,4)),
        ('crank sensor',cyl('X',64,105,55,-239,13.8)),
        ('pump',cyl('Z',282,292,px,py,38.9)),
        *[(f'filter bolt {i+1}',cyl('X',101,105.5,y,z,3.2)) for i,(y,z) in enumerate(filter_bolts)]],False)
    group('oil filter bolt rims',[(p,ann('X',104.5,105.5,p[0],p[1],4.4,4.95)) for p in filter_bolts],True)
    if failures: raise AssertionError(failures)
    results.update(casting_mm3=volume(body),solid_count=7,liner_interference_mm3=tables['dry liner fit']['unwanted_mm3'],
                   verified_head_bolt_holes=len(centres_h),main_bearings=len(mains),filter_bolt_holes=len(filter_bolts),
                   continuous_volume_checks=tables)
    p=Path(__file__).resolve().parents[1]/'assets'/'block-validation.json'
    p.write_text(json.dumps(results,indent=2))
    print('PASS all B-rep volume checks',flush=True)
    return results
