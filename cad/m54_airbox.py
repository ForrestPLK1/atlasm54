"""E46 330Ci. Vehicle coordinates, millimetres. ETK 13_0906 and bay photo.
Only the filter envelope is dimensioned by MANN. Mounts are estimates."""
import cadquery as cq
from m54_intake_timing import V,S,W,E,box,cyl,rounded_wire_y,fuse,cut,one,vol
X,Z=383,309
PORT=(237,251,363)
MA=(365,371,193)
MB=(365,371,103)
MD=(V(*MB)-V(*MA)).normalized()
MID=(365,267,43)
DOWN=V(0,-1,0)
SPLIT=(169,405,452)
SD=V(0,-.38,-1).normalized()

def outline(pts,y,r):
    w=W.makePolygon([V(x,y,z) for x,z in pts],close=True)
    return w.fillet2D(r,w.Vertices())
def sections(rows):
    pts=[(-137,-105),(117,-105),(137,-86),(137,94),(126,105),(-114,105),(-137,83)]
    return S.makeLoft([outline([(X+x*s,Z+z*t) for x,z in pts],y,r) for y,s,t,r in rows],True)
def rect(lo,hi,w,d,r=5):
    return S.extrudeLinear(rounded_wire_y(lo,X,Z,w/2,d/2,r),[],V(0,hi-lo,0))
def sleeve(x,y,z,ro,ri,h):
    return cut(cyl((x,y,z),(0,1,0),ro,h),[cyl((x,y-1,z),(0,1,0),ri,h+2)])
def airbox():
    skin=sections([(144,.69,.65,13),(205,.89,.86,11),(256,.96,.96,8),(315,1,1,7),(323,1,1,7)])
    core=sections([(149,.655,.61,10),(205,.85,.81,8),(256,.924,.91,6),(308,.958,.94,5)])
    collar=box((252,251,363),(30,70,78),6)
    body=one(cut(fuse([skin,collar]),[core,rect(306,312,230,166,3),
        rect(310.5,325,245,180,5),box((251,251,363),(46,60,68),6)]),'dirty chamber and gasket rebate')
    extras=[]
    for z in [245,373]:
        foot=box((518,263,z),(40,12,32),4)
        body=one(cut(fuse([body,foot]),[cyl((527,255,z),(0,1,0),8,16)]),'mount pad')
        extras += [('grommet',sleeve(527,257,z,7.95,4,12),5),('spacer',sleeve(527,256,z,3.98,3.2,14),0)]
    # Retaining springs over the parting line. Datum is the outer wall.
    for x,z,a in [(520,256,0),(520,357,0),(246,247,180),(319,414,-90),(465,414,-90)]:
        def pose(s):return s.rotate((0,0,0),(0,1,0),a).translate((x,0,z))
        foot=pose(box((2,305,0),(10,13,22),1.8))
        body=one(fuse([body,foot]),'clip mount')
        clip=fuse([box((8,320,0),(2,29,16),.75),box((4.6,334,0),(8.8,2,16),.7)])
        extras.append(('spring_clip',pose(clip),3))
    return [('lower_shell',body,4)]+extras
def lid():
    roof=sections([(323,1,1,7),(331,1,1,7),(411,.98,.98,9),(418,.965,.965,9),(421,.936,.936,9)])
    # Narrow molded skirt around the split line, relieved below the springs.
    skirt=sections([(323,1.016,1.02,8),(324,1.023,1.03,8),(329,1.023,1.03,8),(331,1,1,7)])
    roof=fuse([roof,skirt])
    void=sections([(321,.938,.938,5),(331,.938,.938,5),(410,.92,.92,6),(416,.905,.905,6)])
    p=V(*MA)
    neck=S.makeCylinder(48,38,p-MD*38,MD)
    bore=S.makeCylinder(41,54,p-MD*52,MD)
    body=one(cut(fuse([roof,neck]),[void,bore,S.makeCylinder(48.2,35,p,MD)]),'flat asymmetric lid')
    return [('lid',body,4)]
def filter_element():
    seal=cut(rect(310.5,323,243,178),[rect(309,324,228,164,3)])
    # Folded paper reaches the frame along both side rails.
    points=[(X-113+226*i/92,265.45+(53 if i%2 else 0)) for i in range(93)]
    poly=points+[(x,y-.45) for x,y in reversed(points)]
    w=W.makePolygon([V(x,y,Z-82) for x,y in poly],close=True)
    return [('seal',seal,7),('pleats',S.extrudeLinear(w,[],V(0,0,164)),15)]
def ellipse_solid(points,major,minor,start,end,extension=0):
    ps=[V(*q) for q in points]
    ws=[]
    for i,p in enumerate(ps):
        t=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
        if i==0:
            t=start.normalized()
            p=p-t*extension
        if i==len(ps)-1:
            t=end.normalized()
            p=p+t*extension
        u=V(0,1,0).cross(t).normalized()
        ws.append(W.makeEllipse(major[i],minor[i],p,t,u))
    return S.makeLoft(ws,False)

def snorkel():
    pts=[(-146,518),(-142,624),(-117,668),(172,668),(193,657),(208,580),(231,540),(212,511),(165,500),(104,514)]
    def cw(y,scale,r):
        return outline([(44+(x-44)*scale,598+(z-598)*scale) for x,z in pts],y,r)
    cow=S.makeLoft([cw(402,.97,7),cw(408,1,8),cw(433,1,8),cw(438,.98,8)],True)
    cavity=S.makeLoft([cw(406,.93,6),cw(411,.97,6),cw(434,.97,6)],True)
    def inlet(wall):
        ws=[]
        for z,y,b in [(638-wall,419,15),(669,415,17),(695,399,18),(728+wall,383,19)]:
            w=rounded_wire_y(0,25,0,137-wall,b-wall,7-wall)
            ws.append(w.rotate((0,0,0),(1,0,0),-90).translate((0,y,z)))
        return S.makeLoft(ws,True)
    neck=[(151,420,572),(159,420,540),(168,418,498),tuple(V(*SPLIT)-SD*18),SPLIT]
    def exit_duct(w):
        return ellipse_solid(neck,[v-w for v in (47,43,36,32,32)],[v-w for v in (15,16,23,29,29)],V(0,0,-1),SD,w/3)
    outer=one(fuse([cow,inlet(0),exit_duct(0)]),'outer cowl')
    cowl=one(cut(outer,[cavity,inlet(3),exit_duct(3)]),'open cowl')
    for x in [-56,61,179]:
        boss=cyl((x,402,613),(0,1,0),10,36)
        cowl=one(cut(fuse([cowl,boss]),[cyl((x,399,613),(0,1,0),4.6,42),cyl((x,429,613),(0,1,0),8,12)]),'rivet sleeve')
    # The elbow changes direction twice. Circular profiles keep the loft
    # stable across the nearly vertical inflection.
    path=[SPLIT,tuple(V(*SPLIT)+SD*16),(169,384,412),(172,345,380),(177,306,371),(195,268,369),PORT]
    def elbow_loft(w):
        return ellipse_solid(path,[32-w]*len(path),[v-w for v in [29,29,31,32,32,31,29]],SD,V(1,0,0),w/3)
    en=elbow_loft(3)
    ribs=[S.makeCylinder(34,2,V(*SPLIT)+SD*t,SD) for t in (5,11,17)]
    elbow=one(cut(fuse([elbow_loft(0)]+ribs),[en]),'flex elbow')
    label=box((136,438.25,570),(66,.5,34),.2)
    # Simplified warning pictogram. No invented service text.
    def triangle(v):
        return W.makePolygon([V(x,438.5,z) for x,z in v],close=True)
    warning=S.extrudeLinear(triangle([(117,559),(107,579),(127,579)]),
        [triangle([(117,562),(109.5,577.5),(124.5,577.5)])],V(0,.12,0))
    ink=[warning,box((117,438.56,569),(1.6,.12,7)),cyl((117,438.5,575),(0,1,0),1,.12)]
    ink.extend(box((131+w/2,438.56,z),(w,.12,t)) for z,w,t in [(560,33,2),(566,29,1),(570,33,1),(574,31,1),(578,21,1)])
    return [('upper_cowl',cowl,4),('flex_elbow',elbow,5),('label',label,11)]+[('pictogram',q,4) for q in ink]
