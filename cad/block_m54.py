"""AtlasM54: approximate CAD reconstruction of the M54B30 cylinder block.

Coordinate system shared with atlas: X across the bores, Y up, Z forward.
Nominal bore (TIS): 84 mm; main tunnel 65 mm; existing atlas pitch: 91 mm.
Rev 2: dry iron liners encased in integral aluminium cylinder barrels, blind
head threads, positively located front and sensor ports; verified in B-rep.
All other dimensions are reconstruction estimates unless cited in documentation.
This is not a manufacturing or repair model.
CadQuery 2.7 / Open CASCADE 7.8, geometry generated offline, no network.
"""
from pathlib import Path
import math, time, base64, json, struct
import cadquery as cq
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'
OUT.mkdir(exist_ok=True)
t0=time.monotonic()
V=cq.Vector; S=cq.Solid; E=cq.Edge; W=cq.Wire
PAIR=(-1,1); PITCH=91.; CENTRES=[(2.5-i)*PITCH for i in range(6)]
MAINS=[273-i*PITCH for i in range(7)]
AL,ED,ST,IRON,CAST=0,1,2,3,12

def log(msg): print(f'{time.monotonic()-t0:6.1f}s {msg}',flush=True)
def pt(axis,u,v,t):
    return V(u,t,v) if axis=='Y' else V(u,v,t) if axis=='Z' else V(t,u,v)
def direction(axis,n): return (0,n,0) if axis=='Y' else (0,0,n) if axis=='Z' else (n,0,0)
def contour(axis,t,commands):
    """Exact lines and circular arcs; no sampled polygon outline."""
    edges=[]; start=commands[0]; cur=start
    for cmd in commands[1:]:
        if len(cmd)==2:
            if math.dist(cur,cmd)>1e-8: edges.append(E.makeLine(pt(axis,*cur,t),pt(axis,*cmd,t)))
            cur=cmd
        else:
            u,v,x,y=cmd
            edges.append(E.makeThreePointArc(pt(axis,*cur,t),pt(axis,u,v,t),pt(axis,x,y,t)))
            cur=(x,y)
    if math.dist(cur,start)>1e-8: edges.append(E.makeLine(pt(axis,*cur,t),pt(axis,*start,t)))
    return W.assembleEdges(edges)

def rect_wire(axis,t,cx,cy,a,b,r):
    r=min(r,a-.01,b-.01); k=math.sqrt(.5)
    x0,x1=cx-a,cx+a;y0,y1=cy-b,cy+b
    if r<.001: return contour(axis,t,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    return contour(axis,t,[(x0+r,y0),(x1-r,y0),
      (x1-r+r*k,y0+r-r*k,x1,y0+r),(x1,y1-r),
      (x1-r+r*k,y1-r+r*k,x1-r,y1),(x0+r,y1),
      (x0+r-r*k,y1-r+r*k,x0,y1-r),(x0,y0+r),
      (x0+r-r*k,y0+r-r*k,x0+r,y0)])
def rect(axis,lo,hi,cx,cy,a,b,r=0):
    return S.extrudeLinear(rect_wire(axis,lo,cx,cy,a,b,r),[],direction(axis,hi-lo))
def poly(axis,lo,hi,points):
    return S.extrudeLinear(contour(axis,lo,points),[],direction(axis,hi-lo))
def roundpoly(axis,lo,hi,points,r=1.35):
    """Fillets of each planar rib profile before the extrusion/Boolean."""
    w=contour(axis,lo,points)
    w=w.fillet2D(r,w.Vertices())
    return S.extrudeLinear(w,[],direction(axis,hi-lo))
def cylinder(axis,lo,hi,u,v,r):
    return S.makeCylinder(r,hi-lo,pt(axis,u,v,lo),V(*direction(axis,1)))
def cone(axis,lo,hi,u,v,r1,r2):
    return S.makeCone(r1,r2,hi-lo,pt(axis,u,v,lo),V(*direction(axis,1)))
def capsule(axis,lo,hi,a,b,r):
    dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
    if l<1e-7:return cylinder(axis,lo,hi,*a,r)
    ux,uy=dx/l,dy/l;nx,ny=-uy*r,ux*r
    p0=(a[0]+nx,a[1]+ny);p1=(b[0]+nx,b[1]+ny);p2=(b[0]-nx,b[1]-ny);p3=(a[0]-nx,a[1]-ny)
    bmid=(b[0]+ux*r,b[1]+uy*r);amid=(a[0]-ux*r,a[1]-uy*r)
    return S.extrudeLinear(contour(axis,lo,[p0,p1,(*bmid,*p2),p3,(*amid,*p0)]),[],direction(axis,hi-lo))
def union(shapes):
    a,*b=shapes
    return a.fuse(*b,tol=1e-5).clean() if b else a
def cut(shape,cutters):
    return shape.cut(*cutters,tol=1e-5).clean() if cutters else shape
def check(shape,label,single=False):
    solids=shape.Solids()
    if not shape.isValid() or not solids or any(s.Volume()<1e-4 for s in solids): raise RuntimeError(f'{label} invalid')
    if single and len(solids)!=1: raise RuntimeError(f'{label} disconnected: {len(solids)} solids')
    log(f'{label}: valid, {len(solids)} solids, {len(shape.Faces())} faces, {shape.Volume():.0f} mm3')
    return shape

# Six true circular-arc bays on the two longitudinal walls. The same wire
# correspondence at each elevation yields tapered B-spline lofted cast surfaces.
def bay_wire(y,a,b,amp,r=5):
    k=math.sqrt(.5); z0=-b;z1=b
    # Positive x side, rear to front, then negative x side, front to rear.
    seq=[(a-r,z0),(a-r+r*k,z0+r-r*k,a,z0+r),(a,-273)]
    for z in range(-273,273,91): seq.append((a+amp,z+45.5,a,z+91))
    seq.extend([(a,z1-r),(a-r+r*k,z1-r+r*k,a-r,z1),(-a+r,z1),
      (-a+r-r*k,z1-r+r*k,-a,z1-r),(-a,273)])
    for z in range(273,-273,-91):seq.append((-a-amp,z-45.5,-a,z-91))
    seq.extend([(-a,z0+r),(-a+r-r*k,z0+r-r*k,-a+r,z0)])
    return contour('Y',y,seq)
def loft(rows):
    return S.makeLoft([bay_wire(*row) for row in rows],False)
# Upper hollow casting; the oil-side skirt is open at the bottom.
upper_outer=loft([(70,73,288,4),(105,64,287,4),(151,57,286,5),(203,53,285,4)])
upper_inner=loft([(72,64,280,3),(105,57,280,3),(151,50,279,3),(202.8,46.6,279,3)])
upper=cut(upper_outer,[upper_inner])
# Lower crankcase skirt: separate open volume, tapered to oil-pan flange.
lower_outer=loft([(-43,96,291,2),(0,88,289,3),(40,84,288,3),(72,73,288,4)])
lower_inner=loft([(-45,86,282,1),(-2,81,282,1),(40,76,281,2),(69.4,64,280,3)])
lower=cut(lower_outer,[lower_inner])
check(upper,'upper water jacket');check(lower,'open skirt')

# Deck: true circular cylinder lands, along-row bolt bosses, end shoulders.
deck_solids=[S.extrudeLinear(bay_wire(201.8,53,285,4),[],V(0,8.2,0)),
    rect('Y',201.8,210,-1,273,58,16,2.5),rect('Y',201.8,210,2,-278,59,12,2.5),
    rect('Y',201.8,210,65,244,23.5,25,11)]
for z in CENTRES:deck_solids.append(cylinder('Y',201.8,210,0,z,55.8))
for z in MAINS:
    deck_solids.extend([cylinder('Y',201.8,210,-52.5,z,12.5),cylinder('Y',201.8,210,45.8,z,10.6)])
for z,w in [(-1,26),(-128,13),(-207,13)]:deck_solids.append(rect('Y',201.8,210,53,z,9,w,3))
deck=union(deck_solids)
shelf=rect('Y',68,73,0,0,77,281,10)
# Dry liners: the iron is never a wet sleeve floating in the jacket. The
# aluminium barrels are a continuous, siamesed bank with real contact
# around each liner over its full active length. OD and thickness estimated.
# The shallow tapered skirt foundations lead into the bearing bulkhead.
barrels=[]
for z in CENTRES:
    barrels.append(cylinder('Y',70,210,0,z,47.2))
    barrels.append(cone('Y',66,74,0,z,45.2,47.2))
# Deep bolt towers with closed bottoms, supported by cast-in buttresses.
# M10 x 1.5 head holes shown as nominal minor bore + entrance relief, not
# modelled helical threads. Engagement depth is a reconstruction estimate.
head_bolt_rows=(-53,46.5)
HEAD_THREAD_BOTTOM=164.
HEAD_THREAD_R=4.25

# Bore and jacket transfer ports keep the old assembly coordinates, now analytic.
deck_cuts=[cylinder('Y',201,211,0,z,44) for z in CENTRES]
for z in CENTRES:
    for side in PAIR:
        for sign in PAIR: deck_cuts.append(capsule('Y',199,212,(side*40.8,z+sign*29),(side*48.5,z+sign*18),4.35))
for z in MAINS:
    for x in head_bolt_rows:
        deck_cuts.append(cylinder('Y',HEAD_THREAD_BOTTOM,211,x,z,HEAD_THREAD_R))
        deck_cuts.append(cone('Y',HEAD_THREAD_BOTTOM-2.6,HEAD_THREAD_BOTTOM+.03,x,z,.05,HEAD_THREAD_R))
        deck_cuts.append(cone('Y',208.4,210.1,x,z,HEAD_THREAD_R,5.45))
    if abs(z)<260:
        for side in PAIR:deck_cuts.append(cylinder('Y',199,212,side*34,z,3.8))
        deck_cuts.append(cylinder('Y',198,212,-43,z+8.8,3.1))
deck_cuts.extend([rect('Y',199,212,67,244,12.5,15,4.5)])
# Two locating seats on opposite ends of the deck. ETK D=10.5 mm dowel;
# exact coordinates not dimensioned in catalog. Do not equate seats with
# the coolant ports or drill the entire block.
for x,z in [(-43,283),(39,-283)]:
    deck_cuts.extend([cylinder('Y',200,211,x,z,5.25),cone('Y',209.25,210.1,x,z,5.25,5.7)])
shelf_cuts=[cylinder('Y',66,74,0,z,44) for z in CENTRES]

# Oil pan flange, ear extensions and true holes.
sump=union([rect('Y',-47,-40,0,0,99,291,8),rect('Y',-47,-40,0,-280,112,15,5),rect('Y',-47,-40,0,281,104,11,5)])
sump_cuts=[rect('Y',-49,-39,0,0,84,279,14)]
for side in PAIR:
    for z in range(-257,258,58):sump_cuts.append(cylinder('Y',-48,-39,side*92,z,3.7))
    sump_cuts.extend([cylinder('Y',-48,-39,side*102,-279,6.2),cylinder('Y',-48,-39,side*96,280,5.5)])

# Main bearing saddles, integral with the crankcase. Upper semicircles are
# genuinely cylindrical: 65 mm nominal line bore; caps remain separate.
saddles=[]; saddle_cuts=[]
for z in MAINS:
    saddles.append(rect('Z',z-10,z+10,0,41.5,90,41.5,6))
    # Root webs spread the radial bearing load into skirt and cylinder bank.
    for side in PAIR:
        saddles.append(roundpoly('Z',z-10,z+10,[(side*47,8),(side*78,8),(side*90,44),(side*76,76),(side*48,76)],2.3))
    # Cut the tunnel and leave the opening below crank axis.
    saddle_cuts.append(cylinder('Z',z-11,z+11,0,0,32.5))
    for side in PAIR:
        saddles.append(cylinder('Y',0,19,side*64,z,10))
        saddle_cuts.append(cylinder('Y',-2,52,side*64,z,5.25))
# Integral boss lands leading from deck to jacket.
bosses=[]
for z in MAINS:
    for x in head_bolt_rows:
        bosses.append(cylinder('Y',160,204,x,z,10.5))
        bosses.append(cone('Y',155,163,x,z,7.8,10.5))
        sx=1 if x>0 else -1
        bosses.append(roundpoly('Z',z-4.8,z+4.8,[(x-sx*4,160),(x+sx*13,160),(x+sx*12,202),(x-sx*4,202)],1.1))

# Front machining face: union of smooth shoulders, pump rim and threaded bosses.
# Atlas pump includes mount offset (-36,40) and lean datum used by
# its existing model. Its projected centre is (53.823,165.224) mm.
PUMP_X=-36*math.sqrt(.75)+170*.5
PUMP_Y=170*math.sqrt(.75)+18
front_solids=[rect('Z',280,293,-14,83,65,125,4),cylinder('Z',278,293,PUMP_X,PUMP_Y,45),
    rect('Z',280,293,-53,8,34,52,5),rect('Z',280,293,54,10,32,49,6),rect('Z',280,293,82,135,13,22,4)]
for y in [-25,38,86,151,194]:front_solids.append(cylinder('Z',280,293,-70,y,7))
for x,y in [(24,184),(83,166),(88,139),(87,122),(64,104),(22,104)]:front_solids.append(cylinder('Z',280,293,x,y,8))
front=union(front_solids)
# Bore is a real blind pump well at the machined face, and communicates with one return pocket.
front_cuts=[rect('Z',277,295,85,200,25,14,2),rect('Z',277,295,92,55,14,46,5),
    cylinder('Z',279.5,295,PUMP_X,PUMP_Y,39.5),rect('Z',279.5,295,60,119,15,15,10),
    cylinder('Z',275,296,0,0,32.5),rect('Z',281,296,0,-37,45,38,3),
    rect('Z',276,295,-18,74,16,12,3)]
for x,y,r in [(-69,191,3.7),(-65,169,4.3),(-62,99,4),(-69,56,4.8),(-68,14,4.4),(-65,-28,4.7),(5,192,3.8),(3,170,4.7),(24,184,4.2),(83,166,4.7),(88,139,4.6),(87,122,4.5),(64,104,4.5),(22,104,4.5),(11,116,3.9),(10,87,5.7),(64,20,3.9),(68,-32,4.3)]:
    front_cuts.append(cylinder('Z',278,295,x,y,r))
# Back end plate and crank opening.
# ETK 00047760 side view shows the two asymmetric transmission-side
# shoulders, dowel ears and triangular reinforcement at the rear of the
# casting. Their profiles follow that topology; coordinates are estimated.
rear=union([rect('Z',-293,-279,0,77,80,127,17),rect('Z',-293,-279,0,-4,105,43,15),
            cylinder('Z',-293,-279,0,0,76),rect('Z',-293,-279,0,177,57,31,9),
            cylinder('Z',-297,-290,0,0,61),
            roundpoly('Z',-293,-279,[(50,172),(64,206),(80,202),(103,191),(116,184),(116,164),(100,162),(76,173)],2.8),
            roundpoly('Z',-293,-279,[(72,35),(91,25),(110,-17),(128,-28),(128,-44),(99,-44),(78,-33)],3.5)])
rear_cuts=[cylinder('Z',-299,-281,0,0,39),capsule('Z',-295,-281,(-48,140),(-48,163),9),
    cylinder('Z',-295,-277,105,179,5.25),cylinder('Z',-295,-277,116,-32,7.25)]
for x,y in [(-86,-22),(86,-22),(-86,18),(86,18),(-71,76),(71,76),(-62,166),(62,166),(-36,192),(36,192)]:rear_cuts.append(cylinder('Z',-295,-278,x,y,5.4))

# Oil-filter housing land: 3 x M8x55 + 2 x M8x70 + 1 x M8x100 per ETK.
# Hole pattern inferred from previous atlas; exact gasket drawing needed for metrology.
filter_mount=union([rect('X',66,106,77,247,40,26,6),rect('X',67,106,49,231,25,37,8),
                    cylinder('X',78,106,110,263,7),cylinder('X',78,106,110,224,7),
                    cylinder('X',78,106,32,261,8),cylinder('X',78,106,29,201,8),
                    cylinder('X',78,106,78,270,9),cylinder('X',78,106,79,201,10)])
filter_cuts=[rect('X',90,108,92,245,10,21,6),capsule('X',89,108,(95,228),(62,222),10.5),
    rect('X',89,108,58,251,8.4,15,4.5),cylinder('X',89,108,48,258,8),capsule('X',88,108,(36,246),(36,215),7)]
FILTER_BOLT_CENTRES=[(110,263),(110,224),(32,261),(29,201),(78,270),(79,201)]
for y,z in FILTER_BOLT_CENTRES:
    filter_cuts.extend([cylinder('X',88,109,y,z,3.4),cone('X',104.4,106.1,y,z,3.4,4.3)])

# Sidewall stiffeners: continuous rounded rails, cast ribs and machined bosses.
# The ribs originate in the sidewall; no overlapping freestanding skins.
ribs=[]; sidecuts=[]
for side in PAIR:
    # Rounded long rails follow the two broad sections of the casting.
    for y,x,a,h,start,end in [(101,67,6,9,-237,188),(43,87,8,8,-238,276),(4,91,7,6,-231,275),(-22,94,6,6,-235,277),(-40,98,6,7,-281,283)]:
        ribs.append(rect('Z',start,end,side*x,y,a,h/2,2))
    # Seven vertical crossmembers; add lower thin ribs in between.
    for z in MAINS:
        ribs.append(roundpoly('Z',z-6,z+6,[(side*49,199),(side*57,199),(side*69,102),(side*60,101)],1.6))
        ribs.append(roundpoly('Z',z-6,z+6,[(side*60,105),(side*71,105),(side*90,42),(side*80,40)],2.0))
        if -238<z<260:
            ribs.append(roundpoly('Z',z-5,z+5,[(side*80,44),(side*91,44),(side*101,-40),(side*91,-40)],2.0))
    for c in CENTRES:
        for q in [-22,22]:
            z=c+q
            if z>-239:ribs.append(roundpoly('Z',z-2.7,z+2.7,[(side*82,43),(side*92,43),(side*101,-40),(side*91,-40)],1.35))
    # Rear diagonal gusset; spans exact rounded geometry by prism.
    # Side bosses retain previous attachment datums, holes are cut (not black surfaces).
    if side==1:
        points=[(151,-27,8.5,4.5),(162,-187,10.5,4.5),
            (193,-94,8,3.8),(193,-190,8,3.8),(77,-62,9,4.5),(42,116,8.5,5),
            (42,90,9,5),(42,-50,8.5,5),(42,-72,8.5,5),(42,-132,8.5,5),
            (6,-50,8,5),(-31,-50,8,5),(7,166,8,5),(8,89,8,5),(-31,89,8,5),
            (-31,246,8,5),(-31,191,8,5),(-31,-132,8,5),(27,-255,13,8)]
    else:
        points=[(160,102,9,4.8),(43,225,9,5),(43,83,9,5),(43,-8,9,5),
            (43,-99,9,5),(43,-191,9,5),(-26,83,9,5),(-26,-8,9,5),(-26,-99,9,5),
            (-26,-191,9,5),(77,-155,9,5.2),(65,-205,8,5.2),(6,-202,8,4.9),
            (14,225,8,5),(-27,225,8,5),(-30,-250,8,5)]
    for y,z,r,ri in points:
        bx=54+(202-y)*.15 if y>=102 else 69+(105-y)*.23
        if y<40:bx=90+(40-y)*.10
        inner=bx-11;outer=bx+10
        lo,hi=sorted([side*inner,side*outer])
        ribs.append(cylinder('X',lo,hi,y,z,r+3))
        # Tapered pad end on the outward side.
        if side==1:ribs.append(cone('X',outer-2,outer+2,y,z,r+3,r))
        else:ribs.append(cone('X',-outer-2,-outer+2,y,z,r,r+3))
        lo,hi=sorted([side*(outer-11),side*(outer+3)])
        sidecuts.append(cylinder('X',lo,hi,y,z,ri))

# Rear diagonal ribs clearly visible on ETK drawing; not an invented
# evenly repeated rib grid. Both root profiles overlap the rear flange and
# original tapered side wall.
ribs.extend([roundpoly('X',53,76,[(184,-286),(194,-277),(111,-225),(91,-220),(105,-242),(171,-286)],2.1),
             roundpoly('X',73,104,[(81,-282),(87,-268),(32,-226),(-29,-226),(-34,-243),(57,-278)],2.4)])
# Function-specific attachment details from ETK / service training.
# Two knock-sensor flats correspond to existing atlas cylinder groups 1–3,
# 4–6. Center positions (not catalog dimensions) follow the sensor mesh.
for z in [-136,136]:
    ribs.extend([cylinder('X',56,79,143,z,17),cone('X',79,83,143,z,17,14),
                 cylinder('X',82.9,84,143,z,14)])
    sidecuts.extend([cylinder('X',68,85,143,z,4.25),cone('X',82.9,84.2,143,z,4.25,5.5)])
# The crankshaft sensor is mounted THROUGH the crankcase, facing pulse wheel.
# Model bore Ø28 from the currently existing sensor mesh (not an OEM size).
ribs.extend([cylinder('X',74,105,55,-239,19),cylinder('X',88,106,55,-214,9),
             rect('X',88,105,55,-226.5,12,24,7)])
sidecuts.extend([cylinder('X',63,107,55,-239,14.05),cone('X',103.5,106,55,-239,14.05,15),
                 cylinder('X',91,107,55,-214,3.4)])
# Coolant drain is on exhaust side between cyl 4 and 5 (BMW TIS 11 51).
# M14 x 1.5 nominal plug; height and local face size estimated.
DRAIN_Y=95.; DRAIN_Z=(CENTRES[3]+CENTRES[4])/2
ribs.extend([cylinder('X',-85,-65,DRAIN_Y,DRAIN_Z,13),
             cone('X',-88,-84.9,DRAIN_Y,DRAIN_Z,11,13)])
sidecuts.extend([cylinder('X',-89,-53,DRAIN_Y,DRAIN_Z,6.25),
                 cone('X',-88.2,-85.7,DRAIN_Y,DRAIN_Z,7.1,6.25)])
# ETK M24x1.5 plug is shown as a recessed opening in the existing side boss.
# Location unconfirmed, retained from the rev-1 boss datum rather than inventing
# a routed oil gallery inside the cylinder bank.
sidecuts.append(cylinder('X',91,114,27,-255,11.25))
# Build from connected B-rep features, inspect every stage. Features that are
# disconnected from the actual shell are joined or removed, never hidden decals.
log('fusing main casting')
body=union([upper,lower,deck,shelf,sump,front,rear,filter_mount]+barrels+bosses+saddles)
check(body,'base casting before holes',False)
log('fusing cast rails and bosses')
body=union([body]+ribs)
check(body,'cast features before holes',False)
log('cutting analytical bores and mounting holes')
body=cut(body,deck_cuts+shelf_cuts+sump_cuts+saddle_cuts+front_cuts+rear_cuts+filter_cuts+sidecuts)
# Bore below deck and bottom of the jacket; cut through any intersecting
# bulkhead material without removing the surrounding cast sleeves.
body=cut(body,[cylinder('Y',65.9,210.1,0,z,44) for z in CENTRES])
# One connected casting expected. Report and reject disconnected construction.
check(body,'cut casting')
solids=body.Solids()
if len(solids)!=1:
    vols=sorted([(s.Volume(),s.BoundingBox().center.toTuple()) for s in solids],reverse=True)
    log('unconnected casting volumes '+str(vols[:20]))
    raise RuntimeError('casting not one valid solid; refine ribs/attachments')

liners=[]
for z in CENTRES:
    sleeve=cut(cylinder('Y',71,210,0,z,44),[
        cylinder('Y',70,211,0,z,42),
        cone('Y',70.9,71.5,0,z,42.6,42),
        cone('Y',209.5,210.1,0,z,42,42.6)])
    check(sleeve,f'liner at {z}',True);liners.append(sleeve)
# Verify actual bore and tunnel analytically from CAD surfaces (not mesh circles).
def count_cyl(shape,r):
    n=0
    for f in shape.Faces():
        if f.geomType()=='CYLINDER':
            from OCP.BRepAdaptor import BRepAdaptor_Surface
            a=BRepAdaptor_Surface(f.wrapped)
            if abs(a.Cylinder().Radius()-r)<1e-5:n+=1
    return n
assert sum(count_cyl(x,42) for x in liners)==6
assert count_cyl(body,32.5)>=7
log('exact cylindrical liner bores Ø84 and seven Ø65 saddle cuts verified')

# Assembly as actual STEP (seven solids; separate casting and six press-fit liners).
assy=cq.Assembly(name='M54B30_block_reconstruction')
assy.add(body,name='Aluminium_casting',color=cq.Color(.65,.67,.70))
for i,sleeve in enumerate(liners,1):assy.add(sleeve,name=f'Cast_iron_liner_{i}',color=cq.Color(.25,.28,.31))
assy.save(str(OUT/'M54B30-block.step'),exportType='STEP')
log('STEP exported (local candidate; not yet accepted)')
from verify_block import validate_block
validate_block(body,liners,CENTRES,MAINS,HEAD_THREAD_BOTTOM,head_bolt_rows,
               (DRAIN_Y,DRAIN_Z),(PUMP_X,PUMP_Y),FILTER_BOLT_CENTRES)

# Direct CAD tessellation, using absolute linear tolerance and UV normals.
from mesh_from_step import write_mesh
exported=cq.importers.importStep(str(OUT/'M54B30-block.step')).val().Solids()
assert len(exported)==7
exported.sort(key=lambda s:s.Volume(),reverse=True)
write_mesh(exported[0],exported[1:])
from pack_mesh import pack
pack()
import zipfile
with zipfile.ZipFile(OUT/'M54B30-block.step.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as f:
    f.write(OUT/'M54B30-block.step','M54B30-block.step')
print('PASS',flush=True)
