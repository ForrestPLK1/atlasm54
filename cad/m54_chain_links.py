"""Discrete roller-chain reconstruction; CAD prototypes and true pitch-circle
tangent paths. Estimated dimensions matched to the existing atlas crank/cams."""
import math
from pathlib import Path
import cadquery as cq
from m54_intake_timing import (V,S,W,E,cyl,cut,one,log)
from front_chain import PRIMARY,SECOND,save_step
from mesh_front import make_asset
def uniform(path,step=9):
    lengths=[0.]
    for p,q in zip(path,path[1:]):lengths.append(lengths[-1]+math.dist(p,q))
    N=round(lengths[-1]/step);pitch=lengths[-1]/N
    pts=[];j=0
    for i in range(N):
        t=i*pitch
        while lengths[j+1]<t:j+=1
        a,b=path[j:j+2];u=(t-lengths[j])/(lengths[j+1]-lengths[j])
        pts.append((a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1])))
    return pts,pitch
def plate(L,z,t):
    # Link plate with analytic semicircles at the two pin centres and bores.
    r=3.7
    a,b,c,d=V(0,-r,z),V(L,-r,z),V(L,r,z),V(0,r,z)
    w=W.assembleEdges([E.makeLine(a,b),E.makeThreePointArc(b,V(L+r,0,z),c),E.makeLine(c,d),E.makeThreePointArc(d,V(-r,0,z),a)])
    s=S.extrudeLinear(w,[],V(0,0,t))
    return cut(s,[cyl((0,0,z-1),(0,0,1),2.02,t+2),cyl((L,0,z-1),(0,0,1),2.02,t+2)])
def gear(x,y,z,r,pitch):
    n=round(math.tau*r/pitch)
    points=[]
    for i in range(n):
        for off,rad in [(-.5,r-2.7),(-.28,r-2.7),(-.16,r+2.6),(.16,r+2.6),(.28,r-2.7)]:
            a=(i+off)*math.tau/n;points.append(V(x+rad*math.cos(a),y+rad*math.sin(a),z-4.9))
    s=S.extrudeLinear(W.makePolygon(points,close=True),[],V(0,0,9.8))
    return one(cut(s,[cyl((x,y,z-6),(0,0,1),r*.44,12)]),'toothed sprocket')
def chain(path,z,gears):
    pts,pitch=uniform(path);N=len(pts)
    # CAD link geometry generated in local datum then located at each pin.
    plates=[(plate(pitch,-7.3,1.8),plate(pitch,5.5,1.8)),(plate(pitch,-5.1,1.8),plate(pitch,3.3,1.8))]
    pins=cyl((0,0,-7.5),(0,0,1),1.98,15)
    roller=cut(cyl((0,0,-3.3),(0,0,1),3.0,6.6),[cyl((0,0,-4),(0,0,1),2.0,8)])
    props=[]
    for i,p in enumerate(pts):
        q=pts[(i+1)%N];ang=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));L=math.dist(p,q)
        P=plates[i%2] if abs(L-pitch)<.05 else (plate(L,-7.3 if i%2==0 else -5.1,1.8),plate(L,5.5 if i%2==0 else 3.3,1.8))
        loc=cq.Location(V(p[0],p[1],z),V(0,0,1),ang)
        for s in P:props.append(('link_plate',s.located(loc),3))
        props.append(('roller',roller.located(loc),0));props.append(('pin',pins.located(loc),0))
    for x,y,r in gears:props.append(('sprocket',gear(x,y,z,r,pitch),3))
    log(f'{N} separate links, approximate pitch {pitch:.3f} mm')
    return props
if __name__=='__main__':
    shapes=chain(PRIMARY,302,[(0,0,22),(-46,320,40)])+chain(SECOND,282,[(-46,320,39),(46,320,39)])
    save_step('lancuch',shapes);make_asset('lancuch',shapes)
