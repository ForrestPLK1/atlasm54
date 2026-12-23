"""Export a vehicle-upright STEP assembly from the atlas B-Reps (millimetres).
Usage: python cad/e46_assembly.py OUTPUT_DIRECTORY
The pan and mounts are simplified adaptations of the atlas procedural meshes.
"""
from pathlib import Path
import sys
import cadquery as cq
from check_front_assembly import load
from e46_body import make_body,carrier,box,V,W,S,Y,poly,cut,MOUNTS,log
AL=(.66,.7,.74)
BLACK=(.105,.13,.16)
BODY=(.73,.79,.84)
STEEL=(.32,.37,.43)

def add(parent,name,q,color):
    assert q.Solids() and q.isValid(),name
    parent.add(q,name=name,color=cq.Color(*color))

def group(name,parts):
    a=cq.Assembly(name=name)
    for i,(tag,q,m) in enumerate(parts):
        add(a,f'{i+1:03}_{tag}',q,{0:BODY,1:(.83,.87,.9),2:AL,12:STEEL}[m])
    return a

def upright(q):
    return q.rotate((0,0,0),(0,0,1),30)

def pan():
    wires=[]
    for z,d in [(-284,31),(-270,55),(-235,64),(-60,64),(-42,50),(-27,12),(9,0),(264,0),(281,0)]:
        wires.append(poly([(x,y,z) for x,y in [
            (-61,-98),(-54,-118-.7*d),(-28,-131-d),(110,-131-d),(132,-107-.7*d),
            (132,-14),(113,1),(-56,-95)]]))
    return S.makeLoft(wires,True)

def mount(x,s):
    a,y=(73,36) if x>0 else (-101,-21)
    out=cq.Assembly(name='Mount_intake' if x>0 else 'Mount_exhaust')
    add(out,'plate',box((a,y,-s),(22,78,126),7),AL)
    for d in (-1,1):
        for i,(dy,dz,r,end,w) in enumerate([(18,45,14,-19,16),(-24,36,10,-19,16),(12,44,4.4,-6,15)]):
            p=V(a,y+dy,-s+d*dz)
            v=V(x,end,-s+d*w)-p
            add(out,f'rib_{d}_{i}',S.makeCylinder(r,v.Length,p,v.normalized()),AL)
    add(out,'upper_plate',Y(x,-30,s,37,20),AL)
    add(out,'washer',Y(x,-33,s,29,3),STEEL)
    profile=[(-45,42),(-41,46),(-37,45),(-35,44),(-25,48),(9,51),(20,48),(22,50),(28,49),(35,37),(44,30),(48,30)]
    rubber=S.makeLoft([W.makeCircle(r,V(x,-81+offset,-s),V(0,1,0)) for offset,r in profile],True)
    add(out,'isolator',cut(rubber,[Y(x,-150,s,6,28)]),BLACK)
    add(out,'stud',Y(x,-148,s,6,26),STEEL)
    return out

def export(dest):
    dest.mkdir(exist_ok=True,parents=True)
    car=cq.Assembly(name='E46_330Ci')
    shell=group('E46_2_unibody',make_body())
    shell.export(str(dest/'E46_330Ci_skorupa.step'))
    car.add(shell)
    car.add(group('Front_carrier',carrier()))
    motor=cq.Assembly(name='M54B30')
    for n in 'block head uszcz intake timing lancuch vanos disa przep guma icv maf airbox klapafil wkladpow kanal'.split():
        q=upright(cq.Compound.makeCompound(load(n)))
        color=AL if n in 'block head timing vanos przep icv'.split() else STEEL if n in ('uszcz','lancuch') else (.89,.63,.24) if n=='wkladpow' else BLACK
        add(motor,n,q,color)
    add(motor,'sump',pan(),AL)
    add(motor,'pan_flange',upright(box((0,-54,0),(211,14,593),6)),AL)
    for pt in MOUNTS:
        motor.add(mount(*pt))
    car.add(motor)
    log(f'assembly solids {len(car.toCompound().Solids())}')
    car.export(str(dest/'E46_330Ci_M54B30.step'))
    log('STEP export complete')

if __name__=='__main__':
    export(Path(sys.argv[1]))
