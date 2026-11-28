#!/usr/bin/env python3
"""Datos del visor (cad/oruga_visor.json) para la solución definitiva:
polea PETG con buje metálico, rueda sin pestaña y soporte con guías.
Uso: python3 visor_oruga.py <carpeta con las piezas .brep del STEP>"""
import json, math, sys
import cadquery as cq
from shapely.geometry import Point, box
from shapely import affinity
import generar_polea as g
import piezas_oruga as pz

POCKET = 0.92                  # profundidad de los rebajes en el CAD


def tess(shape, tol=0.01):
    v, t = shape.tessellate(tol, 0.25)
    return {"v": [round(c, 3) for p in v for c in (p.x, p.y, p.z)], "i": [i for tri in t for i in tri]}


def pc(poly):
    gs = getattr(poly, "geoms", [poly])
    return [{"ext": [[round(x, 3), round(y, 3)] for x, y in q.exterior.coords],
             "holes": [[[round(x, 3), round(y, 3)] for x, y in h.coords] for h in q.interiors]} for q in gs]


def main():
    folder = sys.argv[1]
    prof = g.PROFILES["XL"]
    body, sec, Ro = pz.pulley()
    hub = pz.hub()
    g.WRAP = 208.0
    belt, _, _, _, _ = g.wrapped_belt(prof, 7, span=16.0)
    bsol = g.belt_solid(belt, (pz.W - 17) / 2, 17)
    ring = g.belt_ring(prof, 7)
    # eje con los rebajes y prisioneros M2,5×2,5 apoyados en ellos
    shaft = cq.Workplane("XY").workplane(offset=-4).circle(2.0).extrude(pz.W + 8).val()
    screws, cuts, holes = [], [], []
    sc = dict(d=2.5, L=2.5, ch=0.25)
    for ang, z in zip(pz.ANGS, pz.Z_SCREWS):
        a = math.radians(ang)
        r0 = 2 - POCKET
        cut = cq.Solid.makeBox(3, 6, 3.5, cq.Vector(0, -3, -1.75)).rotate(
            cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang).translate(cq.Vector(r0 * math.cos(a), r0 * math.sin(a), z))
        shaft = shaft.cut(cut)
        screws.append(dict(mesh=tess(cq.Solid.makeCylinder(1.25, 2.5, cq.Vector(r0 * math.cos(a), r0 * math.sin(a), z),
                                                         cq.Vector(math.cos(a), math.sin(a), 0)), 0.01), role="rebaje"))
        sh2 = Point(0, 0).buffer(2.0, resolution=128).difference(affinity.rotate(box(r0, -3, 3, 3), ang, origin=(0, 0)))
        hub2 = pz.d_shape(pz.HUB_R, pz.HUB_FLAT, pz.FLAT_ANG).difference(Point(0, 0).buffer(2.0, resolution=128))
        hub2 = hub2.difference(affinity.rotate(box(1.5, -pz.TAP25 / 2, 3.5, pz.TAP25 / 2), ang, origin=(0, 0)))
        rect = g.screw_rect(sc, ang, POCKET)
        cuts.append(dict(z=z, shaft=pc(sh2), hub=pc(hub2), screw=pc(rect)))
        holes.append(dict(ang=round(ang % 360, 2), z=z,
                          gap09=round(-g.screw_clash(ring, sc, ang, POCKET), 2),
                          gap05=round(-g.screw_clash(ring, sc, ang, 0.5), 2),
                          gap05_22=round(-g.screw_clash(ring, dict(sc, L=2.2), ang, 0.5), 2)))
    # soporte con guías, rueda sin pestaña y lazo de correa, en coordenadas del ensamble
    H, keep, Hg = pz.holder(folder)
    gone = H.intersect(cq.Solid.makeBox(40, 30, 10, cq.Vector(-20, -15, -94.45 - pz.CUT)))
    T, T2 = pz.tire_flangeless(folder)
    rr = pz.R_TIRE + 1.27 + 0.254
    loop = Point(pz.YC, pz.ZC).buffer(rr + 0.776, resolution=256).union(box(pz.YC - rr - 0.776, pz.ZC, pz.YC + rr + 0.776, pz.ZC + 14))
    loop = loop.difference(Point(pz.YC, pz.ZC).buffer(pz.R_TIRE, resolution=256).union(box(pz.YC - pz.R_TIRE, pz.ZC, pz.YC + pz.R_TIRE, pz.ZC + 15)))
    lsol = cq.Workplane("YZ").workplane(offset=-8.5).polyline(list(loop.exterior.coords)[:-1]).close().extrude(17).val()
    off = cq.Vector(0, -pz.YC, -pz.ZC)
    data = dict(
        width=pz.W, De=2 * Ro, section=pc(sec), ring=pc(ring), cuts=cuts, holes=holes,
        pulley=tess(body.val(), 0.006), hub=tess(hub.val(), 0.006), belt=tess(bsol.val(), 0.02),
        shaft=tess(shaft, 0.01), screws=screws,
        holder=dict(keep=tess(Hg.translate(off), 0.02), gone=tess(gone.translate(off), 0.02),
                    tire=tess(T2.translate(off), 0.02), loop=tess(lsol.translate(off), 0.03)),
    )
    with open("cad/oruga_visor.json", "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("ok", holes)


if __name__ == "__main__":
    main()
