"""Re-import both upright STEP files. Test the three assembly groups against
each other, not internal overlaps between stampings or within the engine."""
import sys
from pathlib import Path
from itertools import combinations
import cadquery as cq
import numpy as np
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box

def bounds(q):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(q.wrapped, box, False, False)
    return box.Get()

def inspect(path, count):
    obj = cq.importers.importStep(str(path)).val()
    solids = obj.Solids()
    assert len(solids) == count, len(solids)
    assert all(s.isValid() and s.Volume() > 0 for s in solids)
    print(path.name, count, 'valid solids', flush=True)
    return obj

def check(dest):
    bare = inspect(dest/'E46_330Ci_skorupa.step', 146)
    car = inspect(dest/'E46_330Ci_M54B30.step', 880)
    groups = [part.Solids() for part in car]
    assert [len(g) for g in groups] == [146, 11, 723], [len(g) for g in groups]
    boxes = [np.array([bounds(q) for q in g]) for g in groups]
    assert np.allclose(boxes[0], [bounds(q) for q in bare.Solids()], atol=.001, rtol=0)
    names = ['body', 'carrier', 'engine']
    print('Shell dimensions', boxes[0][:,3:].max(0)-boxes[0][:,:3].min(0), flush=True)
    # Verify both arms reach the centre and each bolster meets a rail plate.
    for start in (1,6):
        for i,j in [(0,start+1),(start,start+1),(start+1,start+2),
                    (start+2,start+3),(start+3,start+4)]:
            assert groups[1][i].distance(groups[1][j]) < .001, (i,j)
        assert min(groups[1][start+4].distance(p) for p in groups[0][-2:]) < .001
    print('PASS carrier continuity and contact with both rail plates')
    hits = []
    for a,b in combinations(range(3),2):
        A,B = boxes[a],boxes[b]
        sep = np.maximum(A[:,None,:3]-B[None,:,3:],B[None,:,:3]-A[:,None,3:])
        pairs = np.argwhere(sep.max(2) <= .001)
        print(names[a], names[b], len(A)*len(B), 'pairs, candidates',len(pairs), flush=True)
        for i,j in pairs:
            x,y = groups[a][i],groups[b][j]
            common = x.intersect(y,tol=1e-6)
            assert common.isValid(), (a,i,b,j)
            v = sum(abs(s.Volume()) for s in common.Solids())
            print('  ',i,j, 'common volume mm3', round(v,6), flush=True)
            if v > .001:
                hits.append((a,int(i),b,int(j),v))
    assert not hits, hits
    # Lower faces of the two rubber isolators and their seats.
    for x,z in [(-182,-8),(216,-37)]:
        def find(group,ymin,ymax):
            target = np.array([x,ymin,z,x,ymax,z])
            matches = [q for q,bb in zip(groups[group],boxes[group])
                       if np.allclose((bb[:3]+bb[3:])/2,(target[:3]+target[3:])/2,atol=.01)
                       and abs(bb[1]-ymin)<.01 and abs(bb[4]-ymax)<.01]
            assert len(matches)==1, (x,z,group,len(matches))
            return matches[0]
        d = find(1,-162,-126).distance(find(2,-126,-33))
        print('Seat to mount gap mm', x,z,d)
        assert d<.001
    print('PASS cross-group test')

if __name__ == '__main__':
    check(Path(sys.argv[1]))
