"""E46/2 330Ci. Parametric reconstruction, not tooling or repair dimensions.
Atlas vehicle frame in mm. X towards intake, Y up, station s = -Z aft.
Wheelbase from BMW. Absolute axle location, wall gauges and sections estimated.
Panels modelled as separate stampings with local overlap at joining flanges.
"""
import math
import cadquery as cq
from m54_intake_timing import V,S,W,E,box,cyl,cut,orient,log
from front_chain import save_step
AXLE=-35
WB=2725
REAR=AXLE+WB
FLOOR=-217
TOWERS=(514,102)
MOUNTS=((-182,8),(216,37))
def B(x,y,s,w,h,l,r=0):
    return box((x,y,-s),(w,h,l),r)
def Y(x,y,s,r,h):
    return cyl((x,y,-s),(0,1,0),r,h)
def X(x,y,s,r,h):
    return cyl((x,y,-s),(1,0,0),r,h)
def Z(x,y,s,r,h):
    return cyl((x,y,-s),(0,0,-1),r,h)
def poly(a,r=0):
    w=W.makePolygon([V(*p) for p in a],close=True)
    return w.fillet2D(r,w.Vertices()) if r else w
def plate(x,w,pts,r=0):
    return S.extrudeLinear(poly([(x,y,-s) for s,y in pts],r),[],V(w,0,0))
def cross(s,d,pts,r=0):
    return S.extrudeLinear(poly([(x,y,-s) for x,y in pts],r),[],V(0,0,-d))
def section(s,xy):
    return poly([(x,y,-s) for x,y in xy])
def beam(a,b,w,h,r=0):
    a=V(*a); b=V(*b); t=(b-a).normalized()
    u=V(1,0,0) if abs(t.x)<.8 else V(0,0,1)
    wp=cq.Workplane(cq.Plane(origin=a,xDir=u,normal=t)).rect(w,h).extrude((b-a).Length)
    q=wp.val()
    if r:q=q.fillet(r,[e for e in q.Edges() if abs(e.tangentAt().dot(t))>.999])
    return q
def make_body():
    items=[]
    def add(name,obj,m=0,pair=False):
        assert obj.isValid() and len(obj.Solids())==1 and obj.Volume()>0,(name,len(obj.Solids()))
        items.append((name,obj,m))
        if pair:items.append((name+'_LH',obj.mirror('YZ'),m))
    def both(name,obj,m=0):
        add(name,obj,m,True)
    # Door surround, quarter light and rear arch cut through a tapered side pressing.
    # Each station has a swage at belt height, a rolled sill and an inward roof rake.
    def side_wire(s,delta):
        q=[(791,-245),(848,-200),(869,144),(864,373),(850,402),
           (810,443),(783,484),(645,865),(610,917)]
        return section(s,[(x+delta,y) for x,y in q]+[(x+delta-23,y) for x,y in reversed(q)])
    side=S.makeLoft([side_wire(s,d) for s,d in [(348,-20),(1000,0),(1900,0),(2650,8),(3040,0),(3550,-76)]],True)
    door=[(473,-109),(1770,-109),(1840,53),(1800,856),(1360,838),(1150,804),(546,405),(470,300)]
    glass=[(1880,457),(1872,847),(2210,813),(2400,751),(2690,533),(2656,493),(2502,491),(2444,443)]
    outer=[(355,-251),(354,397),(530,462),(1150,877),(1430,918),(1900,937),
           (2210,900),(2430,832),(2905,517),(3500,461),(3520,406),(3520,43),(3220,-126),(3040,-186),(2900,-251)]
    side=side.intersect(plate(480,480,outer,22))
    side=cut(side,[plate(480,480,door,40),plate(480,480,glass,22),X(465,-76,REAR,369,510)])
    both('coupe_side_apertures',side)
    log('side frames')
    # Arch flange follows the actual circular opening, plus wheel tub and inner wall.
    ring=cut(X(814,-76,REAR,385,61),[X(787,-76,REAR,369,110),B(830,-371,REAR,200,300,900)])
    both('arch_return',ring,1)
    tub=cut(X(499,-76,REAR,384,323),[X(508,-76,REAR,376,330),B(650,-425,REAR,420,710,900)])
    both('rear_wheelhouse',tub,2)
    both('rear_damper_cup',cut(Y(538,221,REAR+76,86,123),[Y(538,214,REAR+76,77,121),Y(538,330,REAR+76,36,22)]+
        [Y(538+i,330,REAR+76,6,25) for i in [-56,56]]))
    both('sill',cut(B(786,-178,1343,131,150,1974,22),[B(786,-178,1343,115,131,2000,15)]),2)
    both('pinch_weld',B(778,-250,1335,8,36,1950,3))
    both('sill_step',B(783,-108,1135,120,14,1315,5),1)
    both('hinge_post',cut(B(785,92,422,100,515,93,13),[X(712,y,422,21,160) for y in [-57,102,262]]))
    both('striker_reinforcement',plate(765,54,[(1767,-120),(1893,-120),(1910,453),(1799,432)],18),2)
    for s in [571,2140]:both('jack_socket',cut(B(753,-247,s,92,28,119,7),[B(753,-259,s,58,18,80,5)]),12)
    # Cambered roof: transverse circular arcs with an inner skin. Independent
    # window headers leave clear front and rear glazing apertures.
    roof_rows=[(1132,646,854,37),(1270,648,888,40),(1660,641,912,42),
               (1975,638,906,39),(2200,648,879,34),(2350,665,837,30)]
    def roof_section(s,x,h,c):
        p=lambda u,v:V(u,v,-s)
        return W.assembleEdges([E.makeThreePointArc(p(-x,h),p(0,h+c),p(x,h)),
          E.makeLine(p(x,h),p(x,h-5)),E.makeThreePointArc(p(x,h-5),p(0,h+c-5),p(-x,h-5)),
          E.makeLine(p(-x,h-5),p(-x,h))])
    add('roof',S.makeLoft([roof_section(*q) for q in roof_rows],False),1)
    for s,x,h,c in (roof_rows[0],roof_rows[2],roof_rows[-1]):
        add('roof_bow',S.makeLoft([roof_section(t,x,h-5,c) for t in (s-21,s+21)],True),2)
    for name,row in [
        ('roof_rail',[(s,x-8,h-12) for s,x,h,c in roof_rows]),
        ('A_pillar',[(401,765,375),(557,751,477),(882,682,693),(1150,633,842)]),
        ('sail_inner',[(2330,650,819),(2620,713,637),(2900,749,464)])]:
        for (s,x,y),(t,u,v) in zip(row,row[1:]):
            both(name,beam((x,y,-s),(u,v,-t),51,52,10))
    both('B_pillar',beam((803,363,-1844),(627,877,-1838),48,65,8),2)
    log('roof')
    # Floor halves stop at the transmission tunnel. Drains and plug holes are through cuts.
    floor=cut(B(455,FLOOR,1242,614,9,1470,4),[Y(x,-240,s,r,60) for x,s,r in
        [(345,905,28),(600,990,22),(563,1568,30),(312,1815,24),(692,739,13)]])
    both('footwell',floor)
    for x in [220,285,416,476,620,676]:
        for s,l in [(877,480),(1680,465)]:
            both('floor_bead',B(x,-211,s,22,12,l,5),1)
    for s in [1155,1400]:
        both('seat_rail',cut(B(451,-183,s,585,67,86,10),
            [Y(x,-222,s,9,90) for x in [243,655]]+[Z(x,-181,s-65,17,130) for x in [334,430,535]]),2)
    def tunnel(s,w,h):
        top=[(-w,-220),(-w*.86,h-55),(-w*.62,h),(w*.62,h),(w*.86,h-55),(w,-220)]
        return section(s,top+[(x*.965,y-6 if y>-220 else y) for x,y in reversed(top)])
    add('transmission_tunnel',S.makeLoft([tunnel(*q) for q in [(431,239,181),(794,175,65),
        (1200,154,10),(1925,154,-9),(2235,128,-12)]],True),2)
    for s in [820,1745]:
        both('floor_brace',B(460,-239,s,556,40,55,9),12)
    for x in [351,684]:both('underfloor_rail',B(x,-235,1290,73,53,1620,8),2)
    both('toe_board',beam((474,-215,-523),(474,80,-450),550,10,3))
    both('rear_seat_riser',beam((445,-213,-1965),(445,-44,-2134),600,15,4))
    both('seat_basin',B(438,-45,2232,610,10,211,4))
    add('rear_floor',B(0,-41,2542,1010,12,615,4))
    for s in [2385,2780]:
        add('rear_axle_crossmember',cut(B(0,-90,s,1142,100,98,15),[Y(x,-160,s,14,155) for x in (-415,415)]),12)
    both('rear_rail',B(460,-103,2884,88,108,1164,14),2)
    add('seat_back',cut(cross(2450,18,[(-544,-46),(544,-46),(567,388),(-567,388)],12),
         [B(x,179,2459,455,317,53,26) for x in [-255,255]]))
    shelf=B(0,391,2659,1450,16,422,7)
    add('parcel_shelf',cut(shelf,[Y(x,360,2642,r,57) for x,r in [(-480,105),(480,105),(-170,67),(170,67)]]))
    add('boot_floor',cut(B(0,-40,3183,1510,9,670,3),[Y(0,-65,3141,322,55),
        X(469,-76,REAR,383,423),X(-891,-76,REAR,383,421)]))
    well=S.makeCone(285,330,167,V(0,-207,-3141),V(0,1,0))
    add('spare_wheel_well',cut(well,[S.makeCone(279,325,168,V(0,-199,-3141),V(0,1,0))]),2)
    add('wheel_retainer',Y(0,-200,3141,77,34),12)
    for r in [134,212,260]:add('well_bead',cut(Y(0,-200,3141,r,6),[Y(0,-201,3141,r-12,9)]))
    tail=cross(3497,21,[(-765,-43),(765,-43),(794,444),(544,444),(493,171),(-493,171),(-544,444),(-794,444)],20)
    add('tail_panel',cut(tail,[B(x,323,3504,193,142,75,18) for x in (-658,658)]+[Z(x,52,3490,24,46) for x in [-457,-336,336,457]]))
    both('boot_gutter',beam((704,463,-2864),(614,430,-3495),166,20,7))
    add('rear_header',B(0,452,2850,1436,74,68,16))
    add('boot_sill',B(0,165,3511,1015,24,52,8),1)
    log('floor and trunk')
    # Cowl and firewall. Opening continues the gearbox tunnel.
    firewall=cross(433,18,[(-757,-226),(757,-226),(771,356),(664,410),(-664,410),(-771,356)],22)
    firewall=cut(firewall,[cross(422,45,[(-245,-275),(245,-275),(211,124),(153,180),(-153,180),(-211,124)],12),
         Z(451,217,415,63,59),Z(403,34,415,28,59),Z(-540,231,415,39,59),B(0,320,442,440,87,59,17)])
    add('firewall',firewall)
    add('scuttle',cut(B(0,404,445,1526,36,185,16),[B(x,402,451,194,88,84,21) for x in (-566,-286,0,286,566)]),2)
    add('windscreen_base',B(0,433,526,1500,30,39,10),1)
    for x in [-663,-336,336,663]:
        add('firewall_rib',B(x,188,430,23,308,15,7),1)
    # Front side members and open crush-can ends.
    rail=cut(B(447,-16,-115,102,142,1130,15),
             [B(447,-16,-115,82,120,1154,10)]+[X(370,0,s,21,158) for s in (-610,-442,-317,-166,227,336)])
    both('front_rail',rail,2)
    both('crush_plate',cut(B(447,-16,-685,151,192,14,6),
         [Z(x,y,-709,8,55) for x in (390,504) for y in (-83,51)]+[Z(447,-16,-708,38,53)]))
    both('rail_transition',beam((447,-24,-370),(350,-232,-576),88,84,12),2)
    # Flared inner arches, thin shells and drilled strut cups.
    for sign in (-1,1):
        cx=sign*TOWERS[0]
        loc=lambda y:V(cx,y,-TOWERS[1])
        def cone(ra,rb,a,b):return S.makeCone(ra,rb,b-a,loc(a),V(0,1,0))
        tower=cut(cone(142,111,73,354),[cone(134.5,102,70,345),Y(cx,336,102,45,46)]+
            [Y(cx+74*math.cos(a),338,102+74*math.sin(a),6.6,35) for a in (0,2.0944,4.1888)])
        add('strut_tower',tower)
        add('tower_lip',cut(Y(cx,354,102,104,6),[Y(cx,351,102,87,15)]),1)
    arch=cut(X(550,-84,AXLE,415,210),[X(562,-84,AXLE,405,217),B(650,-377,0,350,662,1140)])
    both('front_wheelhouse',arch,2)
    both('upper_apron',cut(plate(591,17,[(-553,35),(-552,303),(-380,343),(221,361),(437,396),(440,-81),(281,-100),(201,41)],17),
        [X(577,229,s,24,72) for s in (-425,-300,325)]))
    both('wing_rail',cut(beam((606,316,543),(639,370,-435),79,50,9),
        [Y(606+(s+543)*.034,262,s,7,154) for s in [-490,-365,-244,10,212,369]]),1)
    both('front_diagonal',beam((449,7,523),(594,301,456),55,60,8),2)
    both('tower_gusset',beam((516,262,-200),(580,343,-436),90,38,7))
    both('apron_ledge',B(523,64,-68,158,20,869,7))
    both('cowl_corner',beam((621,349,-296),(746,370,-422),101,76,15))
    both('rail_bridge',beam((442,12,-282),(585,197,-335),76,60,8))
    # Local nut plates at the upper face of the removable support.
    both('carrier_plate',cut(B(447,-95,94,115,16,126,6),
        [Y(447,-113,s,8,49) for s in [58,130]]),12)
    return items

def carrier():
    parts=[]
    def add(n,q):
        assert q.isValid() and len(q.Solids())==1,n
        parts.append((n,q,12))
    add('sump_crossmember',B(0,-201,-44,429,62,81,18))
    for x,s in MOUNTS:
        k=1 if x>0 else -1
        pad=cut(Y(x,-162,s,53,36),[Y(x,-166,s,7.5,46)])
        add('rubber_mount_seat',pad)
        add('branch',beam((k*190,-201,42),(x,-180,-s-16),54,42,6))
        add('arm',beam((x,-177,-s-17),(k*259,-164,-119),48,43,9))
        add('outrigger',beam((k*259,-164,-119),(k*443,-141,-94),62,53,8))
        add('bolster',cut(B(k*447,-127,94,105,48,126,9),[Y(k*447,-161,a,8,74) for a in [58,130]]))
    return parts

def build():
    from mesh_front import make_asset
    for target,fn in [('skorupa',make_body),('belka',carrier)]:
        shapes=[(n,orient(s),m) for n,s,m in fn()]
        save_step(target,shapes)
        make_asset(target,shapes)
        log(f'{target} {len(shapes)} solids')
if __name__=='__main__':build()
