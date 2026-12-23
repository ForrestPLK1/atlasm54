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
from m54_airbox import airbox, lid, filter_element, MA, MB, MD, MID, DOWN, snorkel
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
TD=(264,175,43)
def boots():
    # MAF to intermediate coupling; then throttle end. All faces shared.
    p1=[MB,(365,363,73),(365,341,51),(365,311,43),MID]
    dmid=DOWN
    first,core=duct(p1,[44,44,43,43,42],[44,44,43,43,42],4,start=tuplev(MD),end=tuplev(dmid))
    p2=[MID,tuplev(V(*MID)+dmid*19),(355,211,43),(330,185,43),(295,175,43),TD]
    second,core2=duct(p2,[42,42,42,42,42,42],[42]*6,4,start=tuplev(dmid),end=(-1,0,0))
    # Corrugation ribs are short annuli on straight sections, not solid plugs.
    r=[]
    for i in range(4):
        p=V(*MB)+MD*(7+i*5)
        r.append(ring(tuplev(p),tuplev(MD),46,40,2.4))
    # Branch to ICV. The branch shell is joined to the second boot and both
    # internal cores reopened, so this is not overlapping closed hoses.
    # Sweep under the throttle flange, then return parallel to the ICV.
    bp=[(330,185,43),(318,144,61),(291,110,81),(239,97,87),
        (189,98,84),(159,113,68),(151,125,44),(151,125,24)]
    sp=E.makeSpline([V(*p) for p in bp],tangents=(V(0,-1,.4),V(0,0,-1)))
    def sweep(radius):
        return S.sweep(W.makeCircle(radius,V(*bp[0]),sp.tangentAt(0)),[],sp)
    br=sweep(16)
    bc=sweep(12.3)
    second=one(cut(fuse([second,br]),[core2,bc,cyl((252,175,43),(1,0,0),35,28)]),'inner boot and open idle branch')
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
    # Offset the body to clear the throttle flange at X176. The upper
    # adapter sits in the existing Ø32.2 counterbore at Y160..168.2.
    body=cyl((151,125,-65),(0,0,1),22,70)
    inlet=cyl((151,125,1),(0,0,1),16,23)
    def reducer(r):
        return S.makeLoft([W.makeCircle(r,V(x,y,1),V(0,1,0))
            for x,y in [(151,125),(159,151),(159,160)]],True)
    socket=cyl((171,160,1),(0,1,0),16,8.2)
    cast=one(fuse([body,inlet,reducer(16),socket]),'ICV casting')
    bore=S.makeLoft([W.makeCircle(r,V(x,y,1),V(0,1,0))
        for x,y,r in [(151,124,11.8),(159,151,11.8),(165,160,9),
            (171,168.2,12.3),(171,169,12.3)]],True)
    cast=one(cut(cast,[cyl((151,125,-12),(0,0,1),12.3,38),bore]),'ICV open bypass')
    return [('ICV_housing',cast,12),('connector',box((151,125,-78.5),(35,30,27),5),4)]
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
