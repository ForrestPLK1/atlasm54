"""Reconstructed M54 E46 front and intake component CAD in common atlas datum.
Legacy bay coordinates defined by the previous atlas; convert to upright once.
All unspecified dimensions are estimates, not production geometry."""
from pathlib import Path
import math,json
import cadquery as cq
from m54_intake_timing import (V,S,W,E,box,cyl,roundpoly_z,rounded_wire_y,plenum,orient,vehicle,fuse,cut,one,vol,log)
from front_chain import save_step,PRIMARY,SECOND,poly_envelope
OUT=Path(__file__).resolve().parents[1]/'assets'
def norm(a):return V(*a).normalized()
def tuplev(a):return (a.x,a.y,a.z)
def ring(p,d,ro,ri,h):
    p=V(*p);d=norm(d)
    return cut(S.makeCylinder(ro,h,p,d),[S.makeCylinder(ri,h+2,p-d,d)])
def roundbox(c,size,r=2):return box(c,size,r)
def assembly(name,shapes,legacy=False):
    if legacy:shapes=[(n,orient(s),m) for n,s,m in shapes]
    for n,s,m in shapes:
        assert s.isValid() and len(s.Solids()),(name,n)
    save_step(name,shapes)
    # mesh generator uses sidecar solid labels, same export order and geometry.
    import pickle
    return shapes
def frame(points,major,minor,inner=False,start=None,end=None,ruled=False):
    ps=[V(*p) for p in points];ws=[]
    for i,p in enumerate(ps):
        t=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        if i==0 and start:t=norm(start)
        if i==len(ps)-1 and end:t=norm(end)
        u=V(0,1,0).cross(t)
        if u.Length<.05:u=V(1,0,0)-t*t.x
        u=u.normalized()
        if inner and i==0:p=p-t*.65
        if inner and i==len(ps)-1:p=p+t*.65
        a,b=major[i],minor[i]
        # CadQuery ellipse accepts any relative major radius.
        ws.append(W.makeEllipse(a,b,p,t,u))
    return S.makeLoft(ws,ruled)
def duct(points,major,minor,wall=3,start=None,end=None,ruled=False):
    a=frame(points,major,minor,start=start,end=end,ruled=ruled)
    b=frame(points,[r-wall for r in major],[r-wall for r in minor],True,start,end,ruled)
    return one(cut(a,[b]),'open hollow duct'),b
def collar(a,b,ro,ri):
    p=V(*a);q=V(*b);d=(q-p).normalized()
    return ring(a,tuplev(d),ro,ri,(q-p).Length)
def bolt(p,d,r=4,h=8):
    return cyl(p,d,r,h)
def vanos():
    # Mount at Z314 in front of chain plane. Cast kidney-shaped housing and
    # two hydraulic piston cylinders, gasket flange and two solenoid bosses.
    profile=[(-103,281),(-107,308),(-96,346),(-77,360),(-27,364),(-10,350),(9,350),(29,364),(77,360),(97,346),(107,308),(103,281),(64,273),(-64,273)]
    flange=roundpoly_z(profile,314,324,5)
    body=roundpoly_z([(-91,290),(-94,322),(-77,348),(-30,350),(-12,336),(12,336),(30,350),(77,348),(94,322),(91,290),(57,282),(-57,282)],321,347,5)
    ext=[flange,body]
    for x in [-46,46]:
        ext.extend([cyl((x,320,329),(0,0,1),44,40),cyl((x,320,367),(0,0,1),39,8)])
    bolts=[(-84,282),(-36,282),(36,290),(84,282),(-97,321),(97,321),(-68,351),(68,351)]
    for x,y in bolts:ext.append(cyl((x,y,314), (0,0,1),8.2,15))
    # horizontal solenoid bores through asymmetric side bosses
    ext += [cyl((-86,302,338),(-1,0,0),18,38),cyl((86,309,340),(1,0,0),18,35)]
    housing=one(fuse(ext),'VANOS casting')
    holes=[]
    for x in [-46,46]:
        holes += [cyl((x,320,313),(0,0,1),31.5,58),cyl((x,320,363),(0,0,1),34,13)]
    for x,y in bolts:holes.append(cyl((x,y,313),(0,0,1),3.7,18))
    holes += [cyl((-125,302,338),(1,0,0),11.5,39),cyl((85,309,340),(1,0,0),11.5,38)]
    holes.append(cyl((47.1,247.6,313),(0,0,1),34,24)) # local coolant boss clearance
    housing=one(cut(housing,holes),'VANOS hollow piston chambers')
    props=[('cast_housing',housing,12)]
    for x in [-46,46]:
        props += [('front_cap',ring((x,320,363),(0,0,1),33.8,15.2,7),3),('piston',cyl((x,320,334),(0,0,1),30.7,12),6),('piston_rod',cyl((x,320,346),(0,0,1),13.5,26),0),('access_plug',cyl((x,320,370),(0,0,1),15,4),0)]
    for p,d in [((-124,302,338),(-1,0,0)),((121,309,340),(1,0,0))]:
        props += [('solenoid',cyl(p,d,13.4,39),3),('connector',box(tuplev(V(*p)+norm(d)*38+V(0,10,0)),(23,27,22),4),4)]
    for x,y in bolts:props.append(('fastener',cyl((x,y,329),(0,0,1),5.5,5),0))
    assert vol(housing.intersect(cyl((-46,320,315),(0,0,1),30,45),tol=1e-6))<.1
    return props
def gasket():
    # 4mm atlas spacer at Y210..214, with a chain-window extension to the cover.
    top=box((0,212,15),(156,4,606),1)
    front=box((-4,212,303),(174,4,64),1)
    base=fuse([top,front])
    holes=[cyl((0,209,z),(0,1,0),42.2,6) for z in [227.5-i*91 for i in range(6)]]
    holes += [cyl((x,209,z),(0,1,0),5.8,6) for z in [273-i*91 for i in range(7)] for x in [-53,46.5]]
    holes += [poly_envelope(PRIMARY,290,316,7)]
    return [('head_gasket',one(cut(base,holes),'head gasket chain cutout'),3)]
def ruled(rows):return S.makeLoft([rounded_wire_y(*row) for row in rows],True)
def airbox():
    outside=ruled([(117,365,389,96,61,17),(160,365,389,113,80,18),(228,364,391,129,97,17),(320,364,391,133,101,15),(323,364,391,137,104,17)])
    inside=ruled([(122,365,389,91,56,15),(161,365,389,108,75,15),(228,364,391,124,92,14),(321,364,391,128,96,13),(327,364,391,128,96,13)])
    inport=box((238,268,431),(26,60,70),7)
    outside=fuse([outside,inport])
    inhole=box((237,268,431),(42,49,59),6)
    body=one(cut(outside,[inside,inhole]),'lower air filter chamber')
    return [('lower_shell',body,4)]
MA=(352,350,291);MB=(341,268,248);MD=norm(tuplev(V(*MB)-V(*MA)))
def lid():
    outer=plenum([(323,364,391,137,104,17),(331,364,391,133,101,15),(369,364,389,126,94,19),(389,358,381,112,81,22),(394,351,379,94,77,19)])
    inner=plenum([(319,364,391,129,96,13),(331,364,391,128,96,13),(369,364,389,121,89,16),(387,358,381,107,76,19),(389,351,379,90,72,16)])
    p=V(*MA)-MD*39
    neck=S.makeCylinder(48,39,p,MD)
    bore=S.makeCylinder(41,65,p-MD*5,MD)
    base=one(cut(fuse([outer,neck]),[inner,bore]),'upper clean air chamber')
    # Straight shallow reinforcing ribs on roof follow original visual scale.
    ribs=[]
    for x in range(273,440,13):
        y=390-abs(x-352)*.028
        rib=box((x,y,381),(4.5,7,111),1.5)
        if vol(base.intersect(rib,tol=1e-6))>2:ribs.append(rib)
    if ribs:base=one(cut(fuse([base]+ribs),[bore]),'ribbed lid with unobstructed outlet')
    return [('lid',base,4)]
def filter_element():
    seal=one(cut(box((364,311,391),(251,22,187),2.3),[box((364,311,391),(236,26,172),1)]),'filter seal')
    # Continuous zig-zag paper as a thin polygon extruded along z.
    # This is real closed geometry, not coincident zero-thickness surfaces.
    n=42;left=247;right=481;points=[(left+(right-left)*i/(2*n),299+(23 if i%2 else 0)) for i in range(2*n+1)]
    poly=points+[(x,y-.45) for x,y in reversed(points)]
    w=W.makePolygon([V(x,y,305) for x,y in poly],close=True)
    paper=S.extrudeLinear(w,[],V(0,0,172))
    assert paper.isValid()
    return [('rubber_frame',seal,7),('pleated_paper',paper,15)]
def snorkel():
    # A broad and shallow bellmouth tapers first, before it turns down.
    # Construct the hollow loft by sewing corresponding outside and inside
    # lateral B-rep surfaces plus the two planar annular lips. No unstable
    # boolean between nearly coincident large spline lofts.
    points=[(63,410,634),(63,410,575),(105,390,520),(142,340,475),(180,280,431),(225,268,431)]
    maj=[143,91,60,37,31,31];minor=[19,20,22,25,25,25]
    ps=[V(*q) for q in points];directions=[]
    for i,p in enumerate(ps):
        t=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        if i==0:t=V(0,0,-1)
        if i==len(ps)-1:t=V(1,0,0)
        directions.append(t)
    def wires(delta):
        return [W.makeEllipse(a-delta,b-delta,p,t,V(0,1,0).cross(t).normalized()) for p,t,a,b in zip(ps,directions,maj,minor)]
    outer=wires(0);inner=wires(3)
    # Construct each corresponding loft segment, retaining the lateral
    # faces only. Segment end stations are shared exactly.
    faces=[]
    for i in range(len(ps)-1):
        for ws,reverse in [(outer,False),(inner,True)]:
            s=S.makeLoft(ws[i:i+2],True)
            for f in s.Faces():
                if f.geomType()=='PLANE' and (abs((f.Center()-ps[i]).dot(directions[i]))<1e-4 or abs((f.Center()-ps[i+1]).dot(directions[i+1]))<1e-4):continue
                faces.append(cq.Face(f.wrapped.Reversed()) if reverse else f)
    for i in [0,len(ps)-1]:faces.append(cq.Face.makeFromWires(outer[i],[inner[i]]))
    shell=cq.Shell.makeShell(faces)
    solid=S.makeSolid(shell)
    if solid.Volume()<0:solid=cq.Solid(solid.wrapped.Reversed())
    return [('snorkel',one(solid,'open bellmouth shell'),4)]
def maf():
    length=(V(*MB)-V(*MA)).Length
    p=V(*MA);d=MD
    main=ring(tuplev(p),tuplev(d),45,39.5,length)
    bands=[ring(tuplev(p+d*t),tuplev(d),48,39.5,7) for t in (0,length-7)]
    main=one(fuse([main]+bands),'MAF meter bore')
    center=p+d*(length*.53)
    # sensor mounted at side, outside measured bore.
    u=V(1,0,0)-d*d.x;u=u.normalized()
    block=box(tuplev(center+u*44),(29,37,33),5)
    connector=box(tuplev(center+u*60),(18,26,25),4)
    return [('flow_tube',main,4),('electronics',block,13),('connector',connector,5)]
MID=(332,212,158);TD=(264,175,43)
def boots():
    # MAF to intermediate coupling; then throttle end. All faces shared.
    p1=[MB,tuplev(V(*MB)+MD*18),(337,244,204),(332,224,182),MID]
    dmid=norm((-.12,-.40,-1))
    first,core=duct(p1,[44,44,43,43,42],[44,44,43,43,42],4,start=tuplev(MD),end=tuplev(dmid))
    p2=[MID,tuplev(V(*MID)+dmid*20),(323,185,111),(307,175,68),(286,175,43),TD]
    second,core2=duct(p2,[42,42,42,42,42,42],[42]*6,4,start=tuplev(dmid),end=(-1,0,0))
    # Corrugation ribs are short annuli on straight sections, not solid plugs.
    r=[]
    for i in range(4):
        p=V(*MB)+MD*(7+i*5)
        r.append(ring(tuplev(p),tuplev(MD),46,40,2.4))
    # Branch to ICV. The branch shell is joined to the second boot and both
    # internal cores reopened, so this is not overlapping closed hoses.
    bp=[(318,180,95),(296,160,89),(265,150,62),(216,136,35),(188,136,25),(171,136,24)]
    br,bc=duct(bp,[17]*6,[16]*6,3,end=(0,0,-1))
    second=one(cut(fuse([second,br]),[core2,bc,cyl((252,175,43),(1,0,0),35,28),cyl((171,136,18),(0,0,1),11.5,16)]),'inner boot and open idle branch')
    return [('outer_boot',first,5),('inner_boot',second,5)]+[('corrugation',q,5) for q in r]+[
      ('clamp_maf',ring(tuplev(V(*MB)+MD*2),tuplev(MD),46.6,44,6),0),
      ('clamp_mid',ring(tuplev(V(*MID)+dmid*1),tuplev(dmid),44.4,42,6),0),
      ('clamp_throttle',ring((270,175,43),(-1,0,0),44.4,42,6),0)]
def throttle():
    # Exact shared flange plane x196, inlet boot at x264.
    flange=box((202,175,43),(12,105,105),3)
    barrel=cyl((205,175,43),(1,0,0),46,59)
    motor=cyl((235,155,-14),(0,1,0),25,48)
    outer=one(fuse([flange,barrel,motor]),'throttle casting')
    holes=[cyl((195,175,43),(1,0,0),37,71)]
    holes += [cyl((195,y,z),(1,0,0),3.3,15) for y,z in [(134,1),(216,1),(134,85),(216,85)]]
    outer=one(cut(outer,holes),'throttle bore')
    # Butterfly set nearly open for inspection, not solid plug.
    plate=cyl((230,175,43),(1,0,0),36.6,1.8).rotate((230,175,43),(230,175,44),78)
    shaft=cyl((230,175,4),(0,0,1),3,78)
    return [('housing',outer,12),('butterfly',plate,6),('shaft',shaft,0),('electric_cover',box((235,179,-24),(50,39,19),6),4)]
def idle():
    p=(171,136,24);body=cyl((171,136,-65),(0,0,1),22,70)
    inlet=cyl((171,136,1),(0,0,1),16,23)
    outlet=cyl((171,136,1),(0,1,0),16,32)
    cast=one(fuse([body,inlet,outlet]),'ICV casting');cast=one(cut(cast,[cyl((171,136,-12),(0,0,1),12.3,38)]),'ICV inlet');cast=one(cut(cast,[cyl((171,132,1),(0,1,0),12.5,39)]),'ICV open bypass')
    return [('ICV_housing',cast,12),('connector',box((171,136,-76),(35,30,27),5),4)]
def disa():
    # Match the CAD manifold plate x214,y262,z2; distinctive actuator and
    # real butterfly plate inside rectangular aperture, not a blocking cube.
    flange=box((220,262,2),(12,67,131),3)
    housing=box((240,262,2),(32,64,126),9)
    motor=cyl((252,250,33),(1,0,0),27,22)
    body=one(fuse([flange,housing,motor]),'DISA actuator')
    vane=box((180,262,2),(2.8,43,88),1)
    hinge=cyl((190,241,-43),(0,0,1),3.8,90)
    return [('actuator',body,4),('vane',vane,13),('hinge',hinge,0),('plug',box((253,280,-38),(28,20,25),4),5)]
PARTS={'vanos':vanos,'uszcz':gasket,'airbox':airbox,'klapafil':lid,'wkladpow':filter_element,'kanal':snorkel,'maf':maf,'guma':boots,'przep':throttle,'icv':idle,'disa':disa}
if __name__=='__main__':
    import sys
    from mesh_front import make_asset
    for target in sys.argv[1:] or PARTS:
        shapes=PARTS[target]()
        if target not in ('vanos','uszcz'):shapes=[(n,orient(s),m) for n,s,m in shapes]
        save_step(target,shapes)
        make_asset(target,shapes)
