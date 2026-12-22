"""M54B30 head, CAD reconstruction for AtlasM54, not manufacturing geometry.

Existing atlas datum: deck Y=214, cam axis Y=320, pitch=91, front +Z.
TIS valve seat face diameters 32.4/30 mm; 45 degree angle, 1.65mm width.
All undimensioned casting and duct geometry is reconstructed.
"""
from pathlib import Path
import math,time,json,zipfile
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
V=cq.Vector; S=cq.Solid; W=cq.Wire
OUT=Path(__file__).resolve().parents[1]/'assets'
OUT.mkdir(exist_ok=True)
t0=time.monotonic()
CENTRES=[227.5-i*91 for i in range(6)]
MAINS=[273-i*91 for i in range(7)]
def log(s):print(f'{time.monotonic()-t0:.1f}s {s}',flush=True)
def box(c,size,r=0,vertical=False):
    a=cq.Workplane('XY').box(*size).translate(c)
    if r:a=a.edges('|Y' if vertical else None).fillet(r)
    return a.val()
def cylinder(p,d,r,h):return S.makeCylinder(r,h,V(*p),V(*d))
def axial(o,w,r,lo,hi):return S.makeCylinder(r,hi-lo,o+w*lo,w)
def cone(o,w,r1,r2,lo,hi):return S.makeCone(r1,r2,hi-lo,o+w*lo,w)
def fuse(xs):
    a,*bs=xs
    return (a.fuse(*bs,tol=1e-6) if bs else a).clean()
def cut(a,xs):return a.cut(*xs,tol=1e-6).clean() if xs else a
def poly_xz(y,points,h):
    return S.extrudeLinear(W.makePolygon([V(x,y,z) for x,z in points],close=True),[],V(0,h,0))
def axial_box(points,z0,z1):
    return S.extrudeLinear(W.makePolygon([V(x,y,z0) for x,y in points],close=True),[],V(0,0,z1-z0))
def capsule_x(side,y,z,lo,hi,r,span):
    # Oval manifold port: two analytic semicircles and tangent straight edges.
    p=side*lo;h=side*(hi-lo)
    e=cq.Edge
    a,b,c,d=V(p,y-r,z-span),V(p,y-r,z+span),V(p,y+r,z+span),V(p,y+r,z-span)
    wire=W.assembleEdges([e.makeLine(a,b),e.makeThreePointArc(b,V(p,y,z+span+r),c),e.makeLine(c,d),e.makeThreePointArc(d,V(p,y,z-span-r),a)])
    return S.extrudeLinear(wire,[],V(h,0,0))
def capsule_y(x,z,a,b,r,lo,hi):
    # Swept coolant slot in the deck, linear straight segment tangent to arcs.
    dx=b[0]-a[0];dz=b[1]-a[1];L=math.hypot(dx,dz);ux=dx/L;uz=dz/L
    n=(-uz*r,ux*r);e=cq.Edge
    P=lambda q:V(q[0],lo,q[1])
    p0=(a[0]+n[0],a[1]+n[1]);p1=(b[0]+n[0],b[1]+n[1]);p2=(b[0]-n[0],b[1]-n[1]);p3=(a[0]-n[0],a[1]-n[1])
    w=W.assembleEdges([e.makeLine(P(p0),P(p1)),e.makeThreePointArc(P(p1),P((b[0]+ux*r,b[1]+uz*r)),P(p2)),e.makeLine(P(p2),P(p3)),e.makeThreePointArc(P(p3),P((a[0]-ux*r,a[1]-uz*r)),P(p0))])
    return S.extrudeLinear(w,[],V(0,hi-lo,0))
def duct(points,radii):
    # Smooth exact loft with tangent section orientation; not sampled SDF.
    ps=[V(*p) for p in points];ws=[]
    for j,p in enumerate(ps):
        normal=(ps[min(j+1,len(ps)-1)]-ps[max(j-1,0)]).normalized()
        ws.append(W.makeCircle(radii[j],p,normal))
    return S.makeLoft(ws,False)
def check(s,name):
    assert s.isValid(),name+' invalid'
    assert len(s.Solids())==1,(name,'disconnected',len(s.Solids()))
    log(f'{name}: 1 valid solid, {len(s.Faces())} faces, {s.Volume():.2f} mm3')
    return s
def vol(s):return sum(x.Volume() for x in s.Solids())

# Outer aluminum casting: wide machined deck, tapered/scalloped side lobes,
# distinct upper cover rim, individual oval manifold flanges and web roots.
casting=[box((0,221.5,0),(154,15,576),3,True),
         box((0,256.5,0),(145,66,566),7),
         box((0,292,0),(182,20,574),5),
         box((0,309,1),(204,16,580),4),
         box((0,279,-283),(172,58,18),4),
         box((0,242,283),(166,49,32),6),
         box((0,294,281),(196,40,28),5)]
# Connect the cover seal rim to the lower gallery continuously, not only
# through the two end webs. The gallery cut preserves the outer side wall.
for side in (-1,1):casting.append(box((side*94,297,0),(16,28,570),3))
for z in CENTRES:
    for side in (-1,1):
        yp=264 if side>0 else 255
        casting.append(box((side*83,yp,z),(30,49,77 if side>0 else 72),6))
        casting.append(box((side*76,231,z),(20,13,79),3))
    # Central well towers attach to the lower casting and connect to the spine.
    casting.append(cylinder((0,270,z),(0,1,0),18.3,46))
casting.append(box((0,285,0),(30,25,544),4))
for z in MAINS:
    for x in (-53,46.5):
        casting.append(cylinder((x,221,z),(0,1,0),10.5,78))
        casting.append(box((x*.97,246,z),(24,38,17),3))
    for side in (-1,1):
        casting.append(box((side*77,240,z),(22,18,12),2))
# Front coolant boss, rear sensor/plug bosses, individual rail supporting lands.
casting.extend([cylinder((47,242,277),(0,0,1),28,23),
                box((72,230,288),(31,28,24),4),box((-68,231,288),(28,22,25),4)])
log('joining rounded casting features')
body=check(fuse(casting),'base casting')
# Open oil galleries and a machined lip. Leave a connected, thick floor.
# Inner wall radius 8mm, peripheral gasket land retains its flat surface.
upper=[box((0,320,1),(187,66,564),8),box((0,307,280),(166,46,48),8)]
body=check(cut(body,upper),'open gallery')
# Re-add the discrete spark towers, longitudinal spine and bolt towers above
# gallery floor. Every tower overlaps the gallery floor y~287.
tops=[box((0,285,0),(30,23,542),3)]
for z in CENTRES:tops.append(cylinder((0,270,z),(0,1,0),18.3,46))
for z in MAINS:
    for x in (-53,46.5):
        tops.append(cylinder((x,278,z),(0,1,0),10.5,21))
        tops.append(box((x,283,z),(25,11,18),2.5))
body=check(fuse([body]+tops),'gallery and bolt towers')

holes=[];seats=[];guides=[];valves=[]
# Pentroof: planar inclined banks intersect a circular bore outline.
roof=224.466
chamber= axial_box([(-45,211),(45,211),(45,roof-.31*45),(0,roof),(-45,roof-.31*45)],-44,44)
for z in CENTRES:
    holes.append(chamber.translate((0,0,z)).intersect(cylinder((0,211,z),(0,1,0),41.8,20)))
    # Counterbored coaxial spark well. Through from combustion chamber.
    holes.extend([cylinder((0,212,z),(0,1,0),7.05,27),
                  cylinder((0,239,z),(0,1,0),10.6,19.5),
                  cylinder((0,257.5,z),(0,1,0),14.4,64)])
    for side in (-1,1):
        yp=264 if side>0 else 255;span=13.5 if side>0 else 11.5;port_r=13.5 if side>0 else 12.2
        # six separate oval ports each side, splitting to two valve throats.
        holes.append(capsule_x(side,yp,z,60,101,port_r,span))
        # threaded stud pilot holes at corresponding manifold mounting lands
        for e in (-1,1):
            holes.append(cylinder((side*83,yp+13*e,z+e*33),(side,0,0),3.35,18))
        if side<0:holes.append(cylinder((-83,yp+20,z),(-1,0,0),3.6,18))
        for e in (-1,1):
            vz=z+e*17.35; o=V(side*18.6,218.7,vz);w=V(side*.31,1,0).normalized()
            r=16.2 if side>0 else 15;ro=17.0 if side>0 else 15.75;throat=r-2.0
            # Recess receives a discrete annular seat. Exact conical working face.
            holes.append(axial(o,w,ro,-1,5.6))
            holes.append(axial(o,w,throat,5.35,17))
            p=o+w*16
            points=[(side*83,yp,z+e*9),(side*62,yp-5,z+e*11),
                    (side*40,yp-17,vz),(p.x,p.y,p.z)]
            holes.append(duct(points,[port_r*.84,port_r*.82,throat*.77,throat*.9]))
            s=axial(o,w,ro,0,5.5)
            delta=1.65/math.sqrt(2)
            s=cut(s,[cone(o,w,r+.02,r-delta,-.01,delta),cone(o,w,r-delta,throat,delta,3.8),axial(o,w,throat,3.79,5.6)])
            seats.append(s)
            # Guide bush, bore Ø6; upper stem axis follows the valve.
            holes.append(axial(o,w,5.4,35,55))
            holes.append(axial(o,w,3.05,15.5,78))
            guides.append(cut(axial(o,w,5.4,35,55),[axial(o,w,3,34.9,55.1)]))
            valves.append((o,w,r,ro,throat))
        for e in (-1,1):
            holes.append(capsule_y(0,z,(side*40.8,z+e*29),(side*48.5,z+e*18),4.35,213,237))
for z in MAINS:
    for x in (-53,46.5):holes.append(cylinder((x,213,z),(0,1,0),5.65,109))
    if abs(z)<260:
        for s in (-1,1):holes.append(cylinder((s*34,213,z),(0,1,0),3.8,22))
holes.extend([cylinder((47,242,276),(0,0,1),21,29),
              box((76,230,296),(17,16,28),3),
              cylinder((44,277,-302),(0,0,1),10.5,28),
              cylinder((-46,283,-302),(0,0,1),7,27),
              cylinder((-43,214,283),(0,1,0),5.25,8),
              cylinder((39,214,-283),(0,1,0),5.25,8)])
# Sequential groups of Boolean tools: second pass repairs internal fused
# collar/cavity junctions if a CAD kernel compound fails acceptance.
log(f'cutting {len(holes)} analytic cavities and bores')
body=check(cut(body,holes),'finished casting')
assert len(seats)==24 and len(guides)==24
for s in seats+guides:assert s.isValid() and len(s.Solids())==1
def group(name,probes,want_metal=False):
    compound=cq.Compound.makeCompound(probes)
    overlap=vol(body.intersect(compound,tol=1e-6))
    expected=sum(vol(s) for s in probes)
    residual=max(0,expected-overlap) if want_metal else overlap
    log(f'{name}: residual {residual:.7f} mm3')
    report[name]={'residual_mm3':residual,'probe_mm3':expected}
    assert residual<.1,(name,residual)
report={}
group('seat insert intersection',seats)
group('guide insert intersection',guides)
group('14 bolt holes',[cylinder((x,214.1,z),(0,1,0),5.5,84) for z in MAINS for x in (-53,46.5)])
group('6 spark plug bores',[cylinder((0,218,z),(0,1,0),6.95,96) for z in CENTRES])
group('24 valve throat bores',[axial(o,w,r-2.05,.1,15) for o,w,r,ro,t in valves])
group('24 guide bores',[axial(o,w,2.95,35,55) for o,w,r,ro,t in valves])
group('12 manifold openings',[capsule_x(s,264 if s>0 else 255,z,90,100,13.3 if s>0 else 12,13 if s>0 else 11) for z in CENTRES for s in (-1,1)])
# Export the actual 49 solids. The portal geometry is a reconstruction;
# validation establishes topology and clearance, not OEM flow/dimensions.
assy=cq.Assembly(name='M54B30_head_reconstruction')
assy.add(body,name='Aluminium_head',color=cq.Color(.65,.67,.70))
for i,s in enumerate(seats):assy.add(s,name=f'Valve_seat_{i+1}',color=cq.Color(.28,.31,.34))
for i,s in enumerate(guides):assy.add(s,name=f'Valve_guide_{i+1}',color=cq.Color(.65,.48,.30))
step=OUT/'M54B30-head.step';assy.save(str(step),exportType='STEP')
with zipfile.ZipFile(OUT/'M54B30-head.step.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as f:f.write(step,step.name)
(OUT/'head-validation.json').write_text(json.dumps({'solids':49,'casting_mm3':body.Volume(),'casting_faces':len(body.Faces()),'checks':report},indent=2))
log('PASS head B-rep export')
