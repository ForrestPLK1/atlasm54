"""M54 front-end datum reconstruction; chain access chamber follows the actual
atlas chain centres. No OEM production dimensions implied."""
from pathlib import Path
import math, json, zipfile, time
import cadquery as cq
from m54_intake_timing import box, cyl, fuse, cut, one, vol, roundpoly_z, V, S, W, log
OUT=Path(__file__).resolve().parents[1]/'assets'
# Common tangent path between external sprocket pitch circles.
def belt_path(a,b,ra,rb):
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy);theta=math.atan2(dy,dx)
    ang=math.acos((ra-rb)/L)
    n1=theta-ang;n2=theta+ang
    p=lambda c,r,t:(c[0]+r*math.cos(t),c[1]+r*math.sin(t))
    # Start on a at n1, straight to b, arc b n1->n2, straight to a, arc a.
    q=[]
    q.extend([p(a,ra,n1),p(b,rb,n1)])
    q.extend(p(b,rb,n1+(n2-n1)*i/100) for i in range(1,101))
    q.append(p(a,ra,n2))
    q.extend(p(a,ra,n2+(2*math.pi-(n2-n1))*i/100) for i in range(1,101))
    return q
PRIMARY=belt_path((0,0),(-46,320),22,40)
SECOND=belt_path((-46,320),(46,320),39,39)
def poly_envelope(path,z0,z1,margin):
    # Convex hull of oversampled path expanded in the plane. 2D envelope
    # contains sprockets, sideplates and rollers; conservative clearance.
    from scipy.spatial import ConvexHull
    import numpy as np
    pts=np.array([(x+margin*math.cos(i*math.tau/24),y+margin*math.sin(i*math.tau/24)) for x,y in path for i in range(24)])
    hull=ConvexHull(pts);v=pts[hull.vertices]
    w=W.makePolygon([V(float(x),float(y),z0) for x,y in v],close=True)
    return S.extrudeLinear(w,[],V(0,0,z1-z0))
def chain_clearance(margin=6):
    return [poly_envelope(PRIMARY,292,312,margin),poly_envelope(SECOND,272,292,margin)]
def head_front(body):
    # C-shaped front cam-chain chest integral to the head casting.
    # Deck y214, timing cover z335, upper VANOS face z314.
    shell=roundpoly_z([(-91,214),(83,214),(96,235),(102,275),(102,318),(-101,318),(-101,275),(-97,235)],279,335,4)
    # Back and upper faces independent; high portion opens to VANOS / valve cover.
    shell=cut(shell,[box((0,324,326),(224,104,24),0)])
    # Prior coolant boss stays in original datum; extended to thermostat flange.
    boss=cyl((47.1,247.6,286),(0,0,1),33,49)
    shell=fuse([shell,boss])
    # The cavity is open at bottom and top, with a front wall > 312.
    # At high y the wide opening allows installation of both cam gears.
    cavity=box((0,309,293),(184,104,38),5)
    body=one(fuse([body,shell]),'head with integral front chamber')
    body=one(cut(body,chain_clearance(7)+[cavity,cyl((47.1,247.6,275),(0,0,1),25.5,65)]),'head chain chamber and thermostat port')
    return body
def timing_front(body):
    return one(cut(body,[poly_envelope(PRIMARY,292,315,7)]),'lower case chain tunnel')
def assembly_report(head,cover):
    probes=chain_clearance(5.5)
    report={}
    for n,s in [('head',head),('cover',cover)]:
        for i,p in enumerate(probes):
            e=vol(s.intersect(p,tol=1e-6));report[f'{n}_chain_{i}_interference_mm3']=e
            assert e<.15,(n,i,e)
    # A front wall across the chain cavity must exist for y214..273.
    # Probe the middle of both strands from viewer side (z315..335).
    for y in [219,235,250,265]:
        for x in [-57,-17]:
            probe=cyl((x,y,313),(0,0,1),.7,23)
            e=vol(head.intersect(probe,tol=1e-6))
            report[f'front_wall_{x}_{y}_mm3']=e
            assert e>1,(x,y,e)
    return report
def save_step(target,shapes):
    assy=cq.Assembly(name='M54B30_'+target)
    for i,(name,s,mat) in enumerate(shapes):
        assert s.isValid(),(target,name)
        for k,q in enumerate(s.Solids()):
            assy.add(q,name=f'{name}_{i}_{k}',color=cq.Color(*({0:(.69,.71,.73),3:(.27,.30,.34),4:(.16,.19,.23),5:(.10,.12,.15),6:(.63,.47,.29),7:(.77,.38,.18),12:(.55,.59,.63),13:(.25,.28,.32),15:(.93,.86,.64)}.get(mat,(.65,.67,.70)))))
    f=OUT/f'M54B30-{target}.step';assy.save(str(f),exportType='STEP')
    with zipfile.ZipFile(str(f)+'.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:z.write(f,f.name)
    return f
def main():
    H=cq.importers.importStep(str(OUT/'M54B30-head-base.step')).val().Solids()
    T=cq.importers.importStep(str(OUT/'M54B30-timing-base.step')).val().Solids()
    H.sort(key=lambda x:x.Volume(),reverse=True);T.sort(key=lambda x:x.Volume(),reverse=True)
    assert len(H)==49 and len(T)==2
    H[0]=head_front(H[0]);T[0]=timing_front(T[0])
    report=assembly_report(H[0],T[0]);log('PASS head / timing chain envelope and front wall')
    report['head_solid_count']=len(H);report['cover_solid_count']=len(T)
    save_step('head', [('head',H[0],12)]+[('insert',x,3 if x.BoundingBox().zlen>20 else 6) for x in H[1:]])
    save_step('timing',[('casting',T[0],12),('shaft_seal',T[1],5)])
    (OUT/'front-assembly-validation.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
