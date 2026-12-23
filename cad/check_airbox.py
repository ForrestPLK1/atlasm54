"""Check the seven delivered intake STEP archives in vehicle coordinates (mm).
Proxies represent selected nearby atlas components, not the entire engine bay."""
from pathlib import Path
import tempfile, zipfile
import cadquery as cq
from m54_intake_timing import box,cyl,vol,V,log
from m54_airbox import PORT,MA,MB,MID,MD,SD,SPLIT,DOWN

def load(key):
    name=f'M54B30-{key}.step'
    archive=Path(__file__).resolve().parents[1]/'assets'/(name+'.zip')
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(archive) as z:
        path=Path(d)/name
        path.write_bytes(z.read(name))
        parts=cq.importers.importStep(str(path)).val().rotate((0,0,0),(0,0,1),30).Solids()
    assert parts and all(s.isValid() and s.Volume()>0 for s in parts),key
    return sorted(parts,key=lambda p:-p.Volume())

def main():
    duct,base,lid,element,meter,hose=map(load,['kanal','airbox','klapafil','wkladpow','maf','guma'])
    valve=load('icv')
    clear_parts=load('przep')[:1]+load('intake')[:1]
    b=cq.Compound.makeCompound(element).BoundingBox()
    dims=b.xlen,b.zlen,b.ylen
    log(f'filter envelope {dims}')
    assert all(abs(a-b)<.01 for a,b in zip(dims,(243,178,58)))
    failed=[]
    def clear(name,first,second):
        v=sum(vol(a.intersect(b,tol=1e-6)) for a in first for b in second)
        log(f'{name}: {v:.4f} mm3')
        if v>.15:failed.append((name,v))
    clear('element vs shell and lid',element,base+lid)
    clear('lid vs base',lid,base)
    clear('MAF vs housing',meter,base+lid+element)
    clear('MAF vs boots',meter,hose)
    clear('ICV vs boots',valve,hose)
    clear('ICV vs throttle and manifold',valve,clear_parts)
    clear('boots vs throttle and manifold',hose,clear_parts)
    clear('elbow vs cowl',duct[:1],duct[1:2])
    clear('inlet vs housing',duct,base+lid+element)
    for name,p,d,r,h,parts in [
        ('mouth',(25,383,724),V(0,0,1),10,10,duct),
        ('split',SPLIT,SD,23,14,duct),
        ('side port',PORT,V(1,0,0),24,42,duct+base),
        ('MAF inlet',MA,MD,36,26,lid+meter),
        ('MAF outlet',MB,MD,35,20,meter+hose),
        ('boot joint',MID,DOWN,34,14,hose)]:
        clear(name,[cyl(tuple(V(*p)-d*h/2),tuple(d),r,h)],parts)
    for name,c,size in [
        ('fan shroud',(-36,388,537),(470,10,60)),
        ('front rail',(0,359,635),(1084,34,86)),
        ('rail lip',(0,375,649),(1039,11,47)),
        ('radiator',(-13,140,581),(648,436,37)),
        ('headlamp',(524,225,506),(185,173,136)),
        ('lamp cover',(528,307,526),(193,25,132))]:
        clear(name,[box(c,size)],base+lid+duct)
    clear('power steering reservoir',[cyl((175,211,277),(0,1,0),55,110)],duct)
    hose_points=[V(*p) for p in [(84,302,414),(157,310,429),(232,330,462),(295,340,485),(309,340,553)]]
    clear('top coolant hose',[cyl(tuple(a),tuple(b-a),19,(b-a).Length)
          for a,b in zip(hose_points,hose_points[1:])],duct+base+lid)
    clear('headlamp socket',[cyl((482,235,426.5),(0,0,1),41,27)],base+lid+duct)
    assert not failed,failed
    log('PASS intake geometry and selected clearances')
if __name__=='__main__':main()
