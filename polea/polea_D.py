#!/usr/bin/env python3
"""
Variante con agujero en D para eje Ø4 con plano de 0,5 mm (eje a 3,5 mm
sobre el plano). El par pasa por la forma del agujero, no por el roce de
los prisioneros. Los dos M2x2 apoyan sobre el plano (mismo ángulo, centro
de diente, z = 4,5 y 14,5) y solo retienen la polea en sentido axial.

Holgura para impresión en PETG: Ø4,10 y plano a 1,55 del centro (0,05 por lado).
"""
import math
import cadquery as cq
from shapely.geometry import Point, box
from shapely import affinity
import generar_polea as g

D_BORE = 4.10
FLAT_R = 1.55            # distancia del plano del agujero al centro
OUT = "cad"


def main():
    prof = g.PROFILES["XL"]
    N = 7
    pitch = 360 / N
    sec, Rp, Ro = g.pulley_section(prof, N)
    ang = pitch / 2                      # centro de diente (25,71°)
    bore = Point(0, 0).buffer(D_BORE / 2, resolution=128).intersection(box(-5, -5, FLAT_R, 5))
    bore = affinity.rotate(bore, ang, origin=(0, 0))

    pts = list(sec.exterior.coords)[:-1]
    body = cq.Workplane("XY").polyline(pts).close().extrude(g.WIDTH)
    bpts = list(bore.exterior.coords)[:-1]
    body = body.cut(cq.Workplane("XY").polyline(bpts).close().extrude(g.WIDTH))
    a = math.radians(ang)
    d = cq.Vector(math.cos(a), math.sin(a), 0)
    for z in g.SCREW_Z:
        cyl = cq.Solid.makeCylinder(1.6 / 2, 10, cq.Vector(0, 0, z), d)
        body = body.cut(cq.Workplane().add(cyl))
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_M2x2_agujeroD.step")
    cq.exporters.export(body, f"{OUT}/polea_XL_7T_M2x2_agujeroD.stl", tolerance=0.005, angularTolerance=0.1)

    # rosca útil sobre el plano y luz de la punta del M2x2 (apoya en el plano del eje, r = 1,5)
    sc = dict(d=2.0, tap=1.6, L=2.0, ch=0.21)
    ring = g.belt_ring(prof, N)
    clash = g.screw_clash(ring, sc, ang, 0.5)
    thread = sec.intersection(affinity.rotate(box(FLAT_R, -0.01, 8, 0.01), ang, origin=(0, 0))).area / 0.02
    print(f"agujero D: rosca útil {thread:.2f} mm, punta vs correa {clash:+.2f} mm (negativo = luz)")


if __name__ == "__main__":
    main()
