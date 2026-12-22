"""Add the ICV outlet port to the previously reconstructed manifold."""
from pathlib import Path
import cadquery as cq
from m54_intake_timing import cyl,orient,cut,one,vol
from front_chain import save_step
from mesh_front import make_asset
OUT=Path(__file__).resolve().parents[1]/'assets'
if __name__=='__main__':
    s=cq.importers.importStep(str(OUT/'M54B30-intake-base.step')).val().Solids()
    assert len(s)==1
    # Tube spigot ends at y168 on legacy datum. Make the seat and an
    # unobstructed bore into the existing plenum volume.
    cutters=[orient(cyl((171,160,1),(0,1,0),16.1,8.2)),orient(cyl((171,167,1),(0,1,0),12.5,23))]
    body=one(cut(s[0],cutters),'intake manifold ICV opening')
    assert all(vol(body.intersect(t,tol=1e-6))<.1 for t in cutters)
    shapes=[('manifold',body,4)]
    save_step('intake',shapes);make_asset('intake',shapes)
