"""Re-import delivered STEP files and check critical common-datum interfaces.
No claim of a full vehicle collision analysis: only explicit named probes."""
from pathlib import Path
import math,json,zipfile,tempfile
import cadquery as cq
from m54_intake_timing import orient,cyl,vol,V,log
from front_chain import assembly_report
from m54_airbox import MA,MB,MID,PORT,DOWN
OUT=Path(__file__).resolve().parents[1]/'assets'
targets=['head','timing','intake','uszcz','lancuch','vanos','disa','przep','guma','icv','maf','airbox','wkladpow','klapafil','kanal']
def load(n):
    step=OUT/f'M54B30-{n}.step';archive=Path(str(step)+'.zip')
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(archive) as z:
        current=Path(d)/step.name
        current.write_bytes(z.read(step.name))
        q=cq.importers.importStep(str(current)).val().Solids()
    assert q and all(s.isValid() for s in q),n
    q.sort(key=lambda s:s.Volume(),reverse=True)
    log(f'{n}: {len(q)} valid solids reimported')
    return q
def intersect(p,shapes):return sum(vol(x.intersect(p,tol=1e-6)) for x in shapes)
def main():
    sh={n:load(n) for n in targets}
    report={'reimport_solids':{n:len(v) for n,v in sh.items()},'timing':assembly_report(sh['head'][0],sh['timing'][0]),'interface_probes':{}}
    # Non-overlap of primary structural castings, independently of mesh.
    for a,b in [('head','timing'),('head','vanos'),('timing','vanos')]:
        v=intersect(sh[a][0],[sh[b][0]])
        report['timing'][a+'_'+b+'_casting_intersection_mm3']=v
        log(f'{a} vs {b}: {v:.4f} mm3')
    ma=V(*MA);mb=V(*MB);d=(mb-ma).normalized()
    def probe(name,point,axis,r,h,parts):
        t=orient(cyl(tuple(point),tuple(axis),r,h))
        overlap={p:intersect(t,sh[p][:1] if p=='przep' else sh[p]) for p in parts} # throttle casting, excluding movable butterfly and shaft
        report['interface_probes'][name]=overlap
        log(name+' '+str(overlap))
    probe('snorkel to lower box',(PORT[0]-6, *PORT[1:]),(1,0,0),12,16,['kanal','airbox'])
    probe('clean plenum to MAF',ma-d*6,d,15,12,['klapafil','maf'])
    probe('MAF to upper boot',mb-d*6,d,15,12,['maf','guma'])
    probe('two boots connector',V(*MID)-DOWN*5,tuple(DOWN),13,10,['guma'])
    probe('boot to throttle',(259,175,43),(1,0,0),15,10,['przep','guma'])
    probe('throttle to manifold',(191,175,43),(1,0,0),15,10,['przep','intake'])
    probe('boot to ICV',(151,125,20),(0,0,1),6,9,['guma','icv'])
    probe('ICV to manifold',(165,160,1),(6,8.2,0),6,10.16,['icv','intake'])
    (OUT/'front-assembly-checks.json').write_text(json.dumps(report,indent=2))
    failures=[(n,p,v) for n,rs in report['interface_probes'].items() for p,v in rs.items() if v>.15]
    log('PASS all sampled duct openings' if not failures else f'FAIL openings {failures}')
    if failures:raise ValueError(failures)
    assert all(v<.15 for k,v in report['timing'].items() if k.endswith('casting_intersection_mm3')),report['timing']
if __name__=='__main__':main()
