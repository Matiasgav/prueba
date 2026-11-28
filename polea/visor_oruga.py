#!/usr/bin/env python3
"""Datos del visor de la solución elegida (cad/oruga_visor.json)."""
import json, math, sys
import numpy as np
import cadquery as cq
from shapely.geometry import Point, box
from shapely import affinity
import generar_polea as g
import polea_oruga as po

STP = sys.argv[1] if len(sys.argv) > 1 else None


def tess(shape, tol=0.01):
    v, t = shape.tessellate(tol, 0.25)
    return {"v": [round(c, 3) for p in v for c in (p.x, p.y, p.z)], "i": [i for tri in t for i in tri]}


def pc(poly):
    gs = getattr(poly, "geoms", [poly])
    return [{"ext": [[round(x, 3), round(y, 3)] for x, y in q.exterior.coords],
             "holes": [[[round(x, 3), round(y, 3)] for x, y in h.coords] for h in q.interiors]} for q in gs]


def main():
    pr = po.pulley()
    holes = pr["holes_raw"]
    body = pr["body"]
    prof = g.PROFILES["XL"]
    N = 7
    sec, Rp, Ro = pr["sec"], pr["Rp"], pr["Ro"]
    # correa envuelta 208° (abrazamiento real), ancho 17 centrado
    g.WRAP = 208.0
    belt, _, th_a, th_b, n_eng = g.wrapped_belt(prof, N, span=16.0)
    bsol = g.belt_solid(belt, (po.W - 17) / 2, 17)
    # eje con los dos rebajes (opción B: 1,2 mm de profundidad, 3,5 mm de largo)
    shaft = cq.Workplane("XY").workplane(offset=-4).circle(2.0).extrude(po.W + 8).val()
    for h in holes:
        if h["role"] != "rebaje":
            continue
        a = math.radians(h["ang"])
        cut = cq.Solid.makeBox(3, 6, 3.5, cq.Vector(0, -3, -1.75))
        cut = cut.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), h["ang"]).translate(
            cq.Vector(0.8 * math.cos(a), 0.8 * math.sin(a), h["z"]))
        shaft = shaft.cut(cut)
    screws = []
    for h in holes:
        a = math.radians(h["ang"])
        if h["role"] == "rebaje":
            d, L, r0 = 3.0, 3.0, 0.8
        else:
            d, L, r0 = 2.5, 2.0, 2.0
        s = cq.Solid.makeCylinder(d / 2, L, cq.Vector(r0 * math.cos(a), r0 * math.sin(a), h["z"]),
                                  cq.Vector(math.cos(a), math.sin(a), 0))
        screws.append(dict(mesh=tess(s, 0.01), role=h["role"]))
    # cortes en los dos planos de prisioneros
    cuts = []
    for z in po.Z_SCREWS:
        hs_ = [h for h in holes if abs(h["z"] - z) < 1e-6]
        shaft2 = Point(0, 0).buffer(2.0, resolution=128)
        rects = []
        for h in hs_:
            if h["role"] == "rebaje":
                flat = affinity.rotate(box(0.8, -3, 3, 3), h["ang"], origin=(0, 0))
                shaft2 = shaft2.difference(flat)
                sc, depth = dict(d=3.0, L=3.0, ch=0.3), 1.2
            else:
                sc, depth = dict(d=2.5, L=2.0, ch=0.25), 0.0
            rects.append(dict(role=h["role"], poly=pc(g.screw_rect(sc, h["ang"], depth)),
                              ang=round(h["ang"] % 360, 2)))
        ring = g.belt_ring(prof, N)
        cuts.append(dict(z=z, shaft=pc(shaft2), screws=rects))
    ring = g.belt_ring(prof, N)
    data = dict(
        pulley=tess(body.val(), 0.006), belt=tess(bsol.val(), 0.02), shaft=tess(shaft, 0.01),
        screws=screws, section=pc(sec), ring=pc(ring), cuts=cuts, Dp=2 * Rp, De=2 * Ro,
        holes=pr["holes"], width=po.W,
    )
    # soporte de la tensora (original y rebajado) desde el STEP
    if STP:
        import importlib.util
        from OCP.BRepTools import BRepTools
        from OCP.TopoDS import TopoDS_Shape
        from OCP.BRep import BRep_Builder
        s = TopoDS_Shape(); BRepTools.Read_s(s, STP, BRep_Builder())
        H = cq.Shape.cast(s)
        z0 = H.BoundingBox().zmin
        cutz = -94.45 - 2.0
        keep = H.intersect(cq.Solid.makeBox(40, 30, 40, cq.Vector(-20, -15, cutz - 40)))
        gone = H.intersect(cq.Solid.makeBox(40, 30, 10, cq.Vector(-20, -15, cutz)))
        data["holder"] = dict(keep=tess(keep.translate(cq.Vector(0, 0, -z0)), 0.02),
                              gone=tess(gone.translate(cq.Vector(0, 0, -z0)), 0.02))
    with open("cad/oruga_visor.json", "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("ok", n_eng, "dientes engranados (envuelta de visualización)")


if __name__ == "__main__":
    main()
