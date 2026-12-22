"""AtlasM54: independently modelled B-Rep intake (11617525753) and bottom
timing case (11141436720). Catalogue topology, atlas datums, not OEM CAD.

Coordinates X across (intake +X), Y up, Z forward. The original accessories
were drawn in legacy vehicle coordinates; apply -30 degrees around Z when
constructing those manifold interfaces. No external data or network at build.
"""
import math,time,json,zipfile
from pathlib import Path
import cadquery as cq
V=cq.Vector; S=cq.Solid; W=cq.Wire; E=cq.Edge
OUT=Path(__file__).resolve().parents[1]/'assets';OUT.mkdir(exist_ok=True)
t0=time.monotonic()
CENTRES=[227.5-i*91 for i in range(6)]
COS=math.sqrt(.75)
def log(s):print(f'{time.monotonic()-t0:.1f}s {s}',flush=True)
def box(c,size,r=0,axis=None):
    a=cq.Workplane('XY').box(*size).translate(c)
    if r:a=a.edges(axis).fillet(r)
    return a.val()
def cyl(p,d,r,h):return S.makeCylinder(r,h,V(*p),V(*d))
def fuse(parts):
    a,*bs=parts
    return (a.fuse(*bs,tol=1e-6) if bs else a).clean()
def cut(a,tools):
    return a.cut(*tools,tol=1e-6).clean() if tools else a
def vol(s):return sum(x.Volume() for x in s.Solids())
def one(s,name):
    if not s.isValid() or len(s.Solids())!=1:
        log(f'{name} INVALID valid={s.isValid()} solids={len(s.Solids())}')
        for q in s.Solids():log(f'  {q.Volume():.2f} {q.BoundingBox().center}')
        raise ValueError(name)
    log(f'{name}: valid 1 solid, {len(s.Faces())} faces, {s.Volume():.1f} mm3')
    return s
def vehicle(p):
    x,y,z=p
    return (x*COS+y*.5,y*COS-x*.5,z)
def orient(s):return s.rotate((0,0,0),(0,0,1),-30)
def rounded_wire_y(y,cx,cz,a,b,r):
    r=min(r,a-.01,b-.01);q=math.sqrt(.5);x0,x1=cx-a,cx+a;z0,z1=cz-b,cz+b
    p=lambda x,z:V(x,y,z)
    return W.assembleEdges([E.makeLine(p(x0+r,z0),p(x1-r,z0)),
      E.makeThreePointArc(p(x1-r,z0),p(x1-r+r*q,z0+r-r*q),p(x1,z0+r)),
      E.makeLine(p(x1,z0+r),p(x1,z1-r)),
      E.makeThreePointArc(p(x1,z1-r),p(x1-r+r*q,z1-r+r*q),p(x1-r,z1)),
      E.makeLine(p(x1-r,z1),p(x0+r,z1)),
      E.makeThreePointArc(p(x0+r,z1),p(x0+r-r*q,z1-r+r*q),p(x0,z1-r)),
      E.makeLine(p(x0,z1-r),p(x0,z0+r)),
      E.makeThreePointArc(p(x0,z0+r),p(x0+r-r*q,z0+r-r*q),p(x0+r,z0))])
def plenum(rows):return S.makeLoft([rounded_wire_y(*row) for row in rows],False)
def capsule_x(lo,hi,y,z,r,span):
    p=lambda u,v:V(lo,u,v)
    a,b,c,d=p(y-r,z-span),p(y-r,z+span),p(y+r,z+span),p(y+r,z-span)
    w=W.assembleEdges([E.makeLine(a,b),E.makeThreePointArc(b,p(y,z+span+r),c),E.makeLine(c,d),E.makeThreePointArc(d,p(y,z-span-r),a)])
    return S.extrudeLinear(w,[],V(hi-lo,0,0))
def elliptic_loft(points,radii):
    # Section major axis follows projected Z, minor is perpendicular to it
    # and tangent. Exact elliptical B-rep sections, CAD lofts.
    ps=[V(*p) for p in points];ws=[]
    for i,p in enumerate(ps):
        t=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        major=(V(0,0,1)-t*t.dot(V(0,0,1))).normalized()
        rz,ry=radii[i]
        ws.append(W.makeEllipse(rz,ry,p,t,major))
    return S.makeLoft(ws,False)
def roundpoly_z(points,lo,hi,r=2):
    w=W.makePolygon([V(x,y,lo) for x,y in points],close=True)
    if r:w=w.fillet2D(r,w.Vertices())
    return S.extrudeLinear(w,[],V(0,0,hi-lo))
def test_void(body,name,probes,report,tol=.12):
    shape=cq.Compound.makeCompound(probes)
    overlap=vol(body.intersect(shape,tol=1e-6))
    report[name]={'residual_mm3':overlap,'probe_mm3':sum(vol(q) for q in probes)}
    log(f'{name}: {overlap:.5f} mm3 residual')
    if overlap>tol:
        for i,q in enumerate(probes):
            e=vol(body.intersect(q,tol=1e-6))
            if e>.05:log(f'  defect {i}: {e:.4f}, {q.BoundingBox().center}')
        raise ValueError((name,overlap))
def export(name,solids,colors,report):
    assy=cq.Assembly(name='M54B30_'+name)
    for i,(label,s) in enumerate(solids):
        one(s,label);assy.add(s,name=label,color=cq.Color(*colors[i]))
    step=OUT/f'M54B30-{name}.step'
    assy.save(str(step),exportType='STEP')
    with zipfile.ZipFile(OUT/f'M54B30-{name}.step.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as f:f.write(step,step.name)
    (OUT/f'{name}-validation.json').write_text(json.dumps(report,indent=2))
    log(f'PASS {name} STEP')

def intake():
    # 11617525753: broad, tapered reservoir with six individual curved runners.
    # Plenum and legacy accessory seat coordinates are modelled in legacy
    # coordinates, then rotated exactly into the same atlas datum.
    rows=[(164,155,-22,47,218,25),(178,155,-22,57,232,34),(211,155,-22,62,238,37),(252,155,-22,60,238,37),(278,155,-22,49,225,32)]
    innerrows=[(169,155,-22,42,213,22),(180,155,-22,52,227,29),(211,155,-22,57,233,32),(252,155,-22,55,233,32),(272,155,-22,45,220,27)]
    outer=one(plenum(rows),'legacy plenum exterior')
    inner=one(plenum(innerrows),'legacy plenum interior core')
    # DISA plate mates to the *rear* face of the existing adjuster (legacy x214).
    disa_outer=box((202,262,2),(24,68,132),6)
    disa_cut=box((207,262,2),(40,47,93),5)
    # Throttle rear flange legacy x196. Recess on the plenum in this region,
    # M6 bolt lands outside Ø74 inlet and hollow neck into the common plenum.
    throttle_outer=box((186,175,43),(20,105,105),6)
    throttle_recess=box((225,175,43),(58,105,105),3)
    outer=one(cut(fuse([outer,disa_outer,throttle_outer]),[throttle_recess]),'accessory faces')
    outer_parts=[orient(outer)]
    cavities=[orient(inner),orient(disa_cut),orient(cyl((162,175,43),(1,0,0),37,39))]
    # Side shell bolt bosses and gasket flanges; cavities are physical booleans.
    throttle_bolts=[(134,1),(216,1),(134,85),(216,85)]
    for y,z in throttle_bolts:
        outer_parts.append(orient(cyl((180,y,z),(1,0,0),7,16)))
        cavities.append(orient(cyl((179,y,z),(1,0,0),3.1,20)))
    for y,z in [(279,-52),(279,58)]:
        outer_parts.append(orient(cyl((202,y,z),(1,0,0),7,12)))
        cavities.append(orient(cyl((201,y,z),(1,0,0),3.1,17)))
    # Matched face of head at X=98, intake port center Y=264, Z cylinder centers.
    # Individual scalloped seal lands join a continuous molded mounting rail.
    outer_parts.append(box((104,264,0),(12,42,542),3))
    # Nine M7 mounting nuts in ETK; positions align to nine of the existing
    # atlas head's stud bores. Not a dimensioned OEM stud pattern.
    studs=[(251,z-33) for z in CENTRES]+[(277,CENTRES[i]+33) for i in [0,2,4]]
    for y,z in studs:
        outer_parts.append(cyl((98,y,z),(1,0,0),10.0,17))
        cavities.append(cyl((97,y,z),(1,0,0),3.8,20))
    runners=[]; runner_solids=[]; runner_cores=[]
    for z in CENTRES:
        a=z*.88-22
        # The existing assembly's six curved inlets give the initial path,
        # then join the precise new head plane perpendicularly.
        points=[(102,264,z),(121,264,z),vehicle((16,325,z-3)),
                vehicle((49,345,a+6)),vehicle((98,351,a)),vehicle((149,339,a)),
                vehicle((189,310,a)),vehicle((202,276,a)),vehicle((189,245,a)),vehicle((171,221,a))]
        rout=[(32.4,21.5),(32.4,24),(33,27),(34,29),(34,29),(33.5,29),(32,28),(31,26),(30,25),(29,24)]
        rin=[(r-4.1,s-4.1) for r,s in rout]
        runner_solids.append(one(elliptic_loft(points,rout),f'runner outer {z}'))
        core=one(elliptic_loft(points,rin),f'runner core {z}'); cavities.append(core); runner_cores.append(core)
        cavities.append(capsule_x(96,123,264,z,13.55,13.5))
        # Molded intake-injector socket, axis inherited from fuel rail.
        w=V(.414, .910,0).normalized();p=V(113,269,z)
        outer_parts.append(S.makeCylinder(10.2,30,p,w))
        cavities.append(S.makeCylinder(6,33,p-w,w))
        # Flat external reinforcement around the flange and runner root.
        outer_parts.append(box((112,243,z),(15,11,45),2.5))
        runners.append((z,points))
    # Plenum seam and molded rib gussets. The seam follows the actual
    # rounded-rectangle contour and joins the shell at y=211.
    seam=plenum([(207,155,-22,63,239,37),(211,155,-22,65,241,39),(215,155,-22,63,239,37)])
    outer_parts.append(orient(seam))
    # Keep the seam clear of the throttle mating recess after joining all
    # exterior features. Cast-in distribution and sensor pad.
    outer_parts.append(orient(box((117,197,-198),(43,30,22),4)))
    log('fusing intake plenum and six runners')
    body=outer_parts[0]
    for i,part in enumerate(runner_solids + outer_parts[1:],1):
        try:body=one(fuse([body,part]),f'manifold exterior union {i}')
        except ValueError:
            body=one(body.fuse(part).clean(),f'manifold exterior union {i} exact')
    body=one(cut(body,[orient(throttle_recess)]),'throttle face clearance')
    for i,cavity in enumerate(cavities):
        body=one(cut(body,[cavity]),f'cavity {i}')
    report={'solid_count':1,'casting_faces':len(body.Faces()),'volume_mm3':body.Volume(),'checks':{}}
    q=report['checks']
    test_void(body,'six gasket-port mouths',[capsule_x(98.1,108,264,z,13.3,13.25) for z in CENTRES],q)
    test_void(body,'nine M7 mounting bores',[cyl((98.1,y,z),(1,0,0),3.6,12) for y,z in studs],q)
    test_void(body,'throttle inlet',[orient(cyl((183,175,43),(1,0,0),36.8,15))],q)
    test_void(body,'DISA aperture',[orient(box((209,262,2),(7,44,90),5))],q)
    # Probe internal runner cores at a station clear of adjoining runners.
    for z,core in zip(CENTRES,runner_cores):
        join=vol(core.intersect(orient(inner),tol=1e-6))
        assert join>100,(z,join)
        q[f'runner plenum connection {z}']={'overlap_mm3':join}
    test_void(body,'six hollow curved runners',runner_cores,q,1.0)
    export('intake',[('Molded_intake',body)],[(.15,.18,.21)],report)

def timing():
    # The ETK lower cover terminates at the cylinder head/block joint. It has
    # an open rear and a machined shaft seal seat, not a solid rectangle.
    xP= -36*COS+85; yP=170*COS+18
    outline=[(-89,-47),(83,-47),(91,-29),(88,24),(83,81),(91,112),(99,160),(88,200),(65,210),(-63,210),(-83,194),(-87,140),(-83,92),(-90,38)]
    # Broad rear sealing flange and shallow raised ribbed front wall.
    base=roundpoly_z(outline,293,335,4)
    base=cq.Workplane(obj=base).faces('>Z').edges().fillet(2.2).val()
    pump=cyl((xP,yP,293),(0,0,1),46.5,42)
    crank=cyl((0,0,293),(0,0,1),47.5,43)
    # Asymmetric lower stepped pads; thick bosses over the full bolt depth.
    solids=[base,pump,crank,
            box((-71,35,329),(26,60,14),4),box((70,-25,326),(25,40,18),4),
            box((-60,170,325),(22,49,19),3)]
    # Rear cavity follows lower chain path and remains open toward deck.
    # Pocket ends before the front wall; pump passage is independent.
    pocket=roundpoly_z([(-69,-26),(30,-26),(36,5),(21,42),(6,85),(-3,128),(-11,170),(-14,214),(-74,214),(-78,135),(-75,61),(-72,12)],292,325,6)
    lower=one(cut(fuse(solids),[pocket]),'timing casting rear cavity')
    mounting=[(-69,191),(-65,169),(-62,99),(-69,56),(-68,14),(-65,-28),(5,192),(3,170),(87,122),(64,104),(22,104),(10,87),(64,20),(68,-32)]
    bosses=[]
    for x,y in mounting:
        bosses.append(cyl((x,y,293),(0,0,1),7.8,42))
    # Raised cast ribs (rounded, asymmetric), aligned with bolt towers and
    # seal perimeter; remain outside the actual openings.
    def rib(a,b,width=7,lo=333,hi=342):
        dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy);u=-dy/L*width/2;v=dx/L*width/2
        shape=roundpoly_z([(a[0]+u,a[1]+v),(b[0]+u,b[1]+v),(b[0]-u,b[1]-v),(a[0]-u,a[1]-v)],lo,hi,min(2,width*.2))
        return cq.Workplane(obj=shape).faces('>Z').edges().fillet(1.0).val()
    for a,b,w in [((-73,191),(-45,134),8),((-47,136),(-15,94),8),((-69,99),(-34,55),8),
                  ((-66,56),(-33,23),7),((-67,14),(-38,-13),7),((36,30),(64,84),8),
                  ((64,20),(42,-27),8),((10,87),(33,111),8),((-62,-28),(-35,-37),7),
                  ((68,-32),(34,-35),8),((-60,170),(-74,140),7)]:
        bosses.append(rib(a,b,w))
    lower=one(fuse([lower]+bosses),'timing cover ribs and mounting towers')
    # A true bore for the catalogue 48x65x10 radial shaft seal. Rear hub
    # passage is open; seat bore is Ø65, the seal is separate rubber.
    holes=[cyl((0,0,292),(0,0,1),24.5,45),
           cyl((0,0,325),(0,0,1),32.5,13),
           cyl((xP,yP,292),(0,0,1),39.5,50),
           box((60,119,313),(24,23,44),3)]
    # 14 M6 through bores; entrance relief is represented by conical countersinks.
    for x,y in mounting:
        holes.append(cyl((x,y,292),(0,0,1),3.3,52))
        holes.append(S.makeCone(3.3,4.7,1.3,V(x,y,333.8),V(0,0,1)))
    # Two Ø5 dowel holes specified in ETK; positions estimated.
    for x,y in [(-77,118),(78,45)]:holes.append(cyl((x,y,292),(0,0,1),2.5,12))
    lower=one(cut(lower,holes),'finished timing cover')
    seal=one(cut(cyl((0,0,325),(0,0,1),32.5,10),[cyl((0,0,324),(0,0,1),24,12)]),'shaft seal 48x65x10')
    report={'solid_count':2,'casting_faces':len(lower.Faces()),'checks':{}}
    q=report['checks']
    test_void(lower,'shaft seal seat',[seal],q)
    test_void(lower,'crankshaft opening',[cyl((0,0,293),(0,0,1),24.2,41.9)],q)
    test_void(lower,'water pump through opening',[cyl((xP,yP,293),(0,0,1),39.1,41.9)],q)
    test_void(lower,'14 M6 bolt bores',[cyl((x,y,293.1),(0,0,1),3.15,41.8) for x,y in mounting],q)
    # Open rear cavity at 300mm, never simply plate geometry.
    test_void(lower,'rear chain cavity',[box((-37,94,304),(23,178,14),3)],q)
    export('timing',[('Aluminium_timing_cover',lower),('Radial_shaft_seal',seal)],[(.66,.68,.70),(.15,.16,.17)],report)

if __name__=='__main__':
    import sys
    for target in sys.argv[1:] or ['timing','intake']:
        {'timing':timing,'intake':intake}[target]()
